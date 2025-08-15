# 🚀 Quick Start Guide

## Prerequisites

- Python 3.8 or higher
- MetaTrader 5 platform installed
- Telegram account
- Basic knowledge of forex trading

## Step 1: Setup Python Environment

```bash
# Clone the repository
git clone https://github.com/yourusername/AI-Trading-Bot.git
cd AI-Trading-Bot

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

## Step 2: Configure MT5 Account

1. **Copy configuration template:**
```bash
cp config_mt5.py.example config_mt5.py
```

2. **Edit config_mt5.py with your MT5 credentials:**
```python
MT5_ACCOUNTS = {
    "demo": {
        "account": 95423996,  # Your demo account
        "password": "YourPassword",
        "server": "MetaQuotes-Demo",
        "leverage": 500
    }
}
```

## Step 3: Setup Telegram Bot

1. **Create a new bot with @BotFather:**
   - Open Telegram and search for @BotFather
   - Send `/newbot` and follow instructions
   - Save your bot token

2. **Get your Chat ID:**
   - Send a message to your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Find your chat ID in the response

3. **Update config_mt5.py:**
```python
TELEGRAM_CONFIG = {
    "bot_token": "7675952899:AAGmu57n6e6TlVz2iCyXjJ0US9yZJZRnNRs",
    "chat_id": "7702961587"
}
```

## Step 4: Test the Setup

```bash
# Test MT5 connection
python test_mt5_connection.py

# Test Telegram bot
python test_telegram_bot.py
```

## Step 5: Run the Trading Bot

```bash
# Start the main bot with tracking
python enhanced_telegram_bot_with_tracking.py

# Or start with AI predictions
python ai_bot_macos.py
```

## Step 6: Access Dashboard (Optional)

```bash
# Install Node.js dependencies
npm install

# Start the web dashboard
npm start
```

## First Commands to Try

Open Telegram and send these commands to your bot:

- `/start` - Show main menu
- `/market_status` - Check market sessions
- `/best_market` - Get AI recommendations
- `/lot_size` - Calculate position sizes
- `/trade_start EURUSD buy 0.01 1.1700 1.1650 1.1800` - Start tracking a trade

## 🛡️ Important Safety Tips

1. **Always start with demo account**
2. **Never risk more than 1% per trade**
3. **Use stop losses on every trade**
4. **Monitor performance regularly**
5. **Start with small position sizes**

## 🔧 Troubleshooting

### Common Issues:

**MT5 Connection Failed:**
- Check credentials in config_mt5.py
- Ensure MT5 is running
- Verify server name

**Telegram Bot Not Responding:**
- Check bot token and chat ID
- Verify internet connection
- Check bot permissions

**Missing Dependencies:**
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

## 📞 Getting Help

- Check the [Full Documentation](README.md)
- Open an [Issue on GitHub](https://github.com/yourusername/AI-Trading-Bot/issues)
- Join our [Telegram Group](https://t.me/AtlasTraderAIBot)

---

**Happy Trading! 🎯**
