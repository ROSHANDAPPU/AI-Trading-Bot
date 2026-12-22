"""Read-only OANDA practice connector. No real or practice orders are sent."""
from __future__ import annotations
import argparse
import json
import os
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import HTTPRedirectHandler, Request, build_opener

BASE = "https://api-fxpractice.oanda.com/v3"
ACCOUNT_ID = re.compile(r"^[0-9-]{8,32}$")
INSTRUMENT = re.compile(r"^[A-Z0-9]{2,12}_[A-Z0-9]{2,12}$")
GRANULARITIES = ("M1", "M5", "M15", "M30", "H1", "H4", "D", "W")

class PracticeError(RuntimeError):
    pass

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None

class PracticeClient:
    def __init__(self, token: str, account_id: str | None = None, opener=None):
        if not token or any(c.isspace() for c in token):
            raise PracticeError("Set OANDA_PRACTICE_TOKEN securely; never commit it.")
        if account_id and not ACCOUNT_ID.fullmatch(account_id):
            raise PracticeError("Invalid practice account ID format.")
        self._token = token
        self.account_id = account_id
        self._opener = opener or build_opener(NoRedirect())

    @classmethod
    def from_environment(cls):
        if os.getenv("OANDA_ENV", "practice") != "practice":
            raise PracticeError("Only practice mode is supported.")
        return cls(os.getenv("OANDA_PRACTICE_TOKEN", ""), os.getenv("OANDA_PRACTICE_ACCOUNT_ID"))

    def _get(self, path: str, params=None):
        # Path is composed only by methods below; endpoint is fixed, and redirects are blocked.
        url = BASE + path + ("?" + urlencode(params) if params else "")
        req = Request(url, headers={"Authorization": "Bearer " + self._token,
                                    "Accept": "application/json"}, method="GET")
        try:
            with self._opener.open(req, timeout=15) as res:
                return json.load(res)
        except HTTPError as e:
            raise PracticeError(f"OANDA practice returned HTTP {e.code}. Check credentials or request.") from None
        except (URLError, TimeoutError, ValueError):
            raise PracticeError("Practice API unavailable or returned invalid data.") from None

    def verify_account(self):
        ids = [i["id"] for i in self._get("/accounts").get("accounts", [])
               if isinstance(i, dict) and "id" in i]
        if self.account_id is None and len(ids) == 1:
            self.account_id = ids[0]
        if not self.account_id or self.account_id not in ids or not ACCOUNT_ID.fullmatch(self.account_id):
            raise PracticeError("Select a valid account from your practice HUB in OANDA_PRACTICE_ACCOUNT_ID.")
        return {"status": "connected", "environment": "practice", "access": "read-only"}

    def instruments(self):
        self.verify_account()
        return self._get(f"/accounts/{self.account_id}/instruments").get("instruments", [])

    def candles(self, instrument, granularity="M15", count=100):
        if not INSTRUMENT.fullmatch(instrument):
            raise PracticeError("Invalid instrument name, use EUR_USD format.")
        if granularity not in GRANULARITIES or not 1 <= count <= 5000:
            raise PracticeError("Invalid candle granularity or count.")
        allowed = {i["name"] for i in self.instruments()}
        if instrument not in allowed:
            raise PracticeError("Instrument is not offered on this practice account.")
        data = self._get(f"/instruments/{instrument}/candles",
                         {"granularity": granularity, "count": count, "price": "MBA"})
        return [c for c in data.get("candles", []) if c.get("complete") is True]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("check")
    subs.add_parser("instruments")
    candles = subs.add_parser("candles")
    candles.add_argument("instrument")
    candles.add_argument("--granularity", choices=GRANULARITIES, default="M15")
    candles.add_argument("--count", type=int, default=100)
    args = parser.parse_args()
    try:
        client = PracticeClient.from_environment()
        if args.command == "check":
            result = client.verify_account()
        elif args.command == "instruments":
            result = [{k: i.get(k) for k in ("name", "displayName", "type", "pipLocation")} for i in client.instruments()]
        else:
            result = client.candles(args.instrument, args.granularity, args.count)
        print(json.dumps(result, indent=2))
        return 0
    except PracticeError as e:
        print(str(e), file=sys.stderr)
        return 1

if __name__ == "__main__":
    sys.exit(main())
