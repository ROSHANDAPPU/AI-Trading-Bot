# OANDA practice bridge: research-only bootstrap

This isolated module does not import or start the existing MT5, Telegram or live trading code. It uses only the Python standard library (Python 3.10+). It cannot send any order, including a simulated broker order. It supports only the OANDA v20 practice REST endpoint and read-only GET requests.

## Setup
1. In your OANDA practice HUB, verify you have a v20 practice account. Create a demo token in Manage API Access.
2. Store the token in a local environment or secret manager; do not paste it into chats, code, issues, logs or GitHub. A token is equivalent to a password and can grant access to multiple subaccounts. Never use a live token.
3. In a private terminal, set OANDA_ENV=practice, OANDA_PRACTICE_TOKEN and, if there is more than one practice account, OANDA_PRACTICE_ACCOUNT_ID. On Bash, use `read -rs OANDA_PRACTICE_TOKEN; export OANDA_PRACTICE_TOKEN` to enter the token without echoing it; do not place it on the command line.
4. Run:

```bash
cd oanda_practice
python3 -m unittest -v
python3 client.py check
python3 client.py instruments
python3 client.py candles EUR_USD --granularity M15 --count 100
```

The check never prints credentials, account IDs or balances. The instrument list is account-specific. Candles include bid, ask and midpoint where offered and exclude unfinished candles. Account verification and candle fetching require network access and your practice credentials. Offline tests use mock responses and do not verify connectivity.

Docs: https://developer.oanda.com/rest-live-v20/development-guide/ and https://developer.oanda.com/rest-live-v20/authentication/

## Training process
Do not put actual personal trading examples or proprietary rules in this public repository. Use a private project and keep trade screenshots sanitized of identifiers.

For every annotated example, capture:
- Strategy version, instrument, date/time and time zone.
- Higher and lower timeframes and the chart state visible prior to entry.
- Session, market context, setup, required confirmation and invalidation.
- Entry criteria, stop, target, position sizing rule, reasons to reject.
- Decision (long, short or stay flat), execution timing, and subsequent outcome separately.
- Market costs (spread, slippage, financing), errors, and post-trade review.

Include winning, losing, and rejected/no-trade examples. Keep training and later chronological holdout periods separate. No model may infer future candles.

## Promotion gates
- Codify and privately version the rules before testing.
- Backtest using appropriate bid/ask execution and realistic costs, out-of-sample walk-forward windows and comparable baselines.
- Require user review of false positives, drawdown, risk limits and exception behavior.
- Paper replay and then a separate OANDA practice adapter after the user approves strategy and risk controls.
- A demo result is not a promise of real returns. This branch contains no live-trading path. Never enable real trading automatically.

No proprietary strategies, credentials or claims of profitability are included.
