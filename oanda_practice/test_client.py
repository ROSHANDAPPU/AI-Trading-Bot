import io
import json
import unittest
from unittest.mock import patch
from client import PracticeClient, PracticeError, BASE

class MockOpener:
    def __init__(self, responses):
        self.responses = list(responses)
        self.requests = []

    def open(self, req, timeout):
        self.requests.append(req)
        return io.BytesIO(json.dumps(self.responses.pop(0)).encode())

class PracticeTests(unittest.TestCase):
    def test_candles_are_complete_and_requests_read_only(self):
        opener = MockOpener([
            {"accounts": [{"id": "101-001-1234567-001"}]},
            {"instruments": [{"name": "EUR_USD"}]},
            {"candles": [{"complete": True, "time": "x"}, {"complete": False}]},
        ])
        client = PracticeClient("fake-token", opener=opener)
        self.assertEqual(client.candles("EUR_USD"), [{"complete": True, "time": "x"}])
        self.assertEqual(len(opener.requests), 3)
        for req in opener.requests:
            self.assertTrue(req.full_url.startswith(BASE + "/"))
            self.assertEqual(req.get_method(), "GET")
        self.assertIn("price=MBA", opener.requests[-1].full_url)

    def test_live_mode_is_rejected(self):
        with patch.dict("os.environ", {"OANDA_ENV": "live"}):
            with self.assertRaises(PracticeError):
                PracticeClient.from_environment()

    def test_missing_token(self):
        with self.assertRaises(PracticeError):
            PracticeClient("")

    def test_unknown_account_rejected(self):
        client = PracticeClient("fake-token", "101-001-1234567-002",
                                MockOpener([{"accounts": [{"id": "101-001-1234567-001"}]}]))
        with self.assertRaises(PracticeError):
            client.verify_account()

    def test_invalid_instrument_no_network(self):
        opener = MockOpener([])
        with self.assertRaises(PracticeError):
            PracticeClient("fake-token", opener=opener).candles("../orders")
        self.assertEqual(opener.requests, [])

    def test_unavailable_instrument(self):
        client = PracticeClient("fake-token", opener=MockOpener([
            {"accounts": [{"id": "101-001-1234567-001"}]}, {"instruments": [{"name": "EUR_USD"}]}]))
        with self.assertRaises(PracticeError):
            client.candles("GBP_USD")

if __name__ == "__main__":
    unittest.main()
