#!/usr/bin/env python3
"""
MT5 Integration Update Notification
"""

import requests

# Telegram config
BOT_TOKEN = "7675952899:AAGmu57n6e6TlVz2iCyXjJ0US9yZJZRnNRs"
CHAT_ID = "7702961587"

def send_message(text):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {"chat_id": CHAT_ID, "text": text, "parse_mode": "Markdown"}
    return requests.post(url, data=data)

if __name__ == "__main__":
    message = """
🔧 **MT5 INTEGRATION UPDATED!**

Based on your MetaTrader 5 connection string, I've configured your bot for:

📊 **Your MT5 Symbols:**
• **EURUSD** - Major currency pair
• **GBPJPY** - Volatile JPY cross pair

🤖 **Bot Updates Applied:**
✅ Trading symbols updated to match your MT5
✅ Price simulation adjusted for GBPJPY
✅ ATR calculations optimized for JPY pairs
✅ Welcome message shows your symbols

📈 **Enhanced Features:**
• `/trade_start EURUSD 0.1 1.1700 1.1800`
• `/trade_start GBPJPY 0.05 185.00 187.00`
• Real-time tracking for both symbols
• Accurate pip calculations for JPY pairs

🔧 **Next Steps:**
1. Update your actual MT5 credentials in `config_mt5.py`
2. Replace `YOUR_DEMO_PASSWORD` with real password
3. Replace `YourBroker-DemoServer` with real server
4. Run `python test_mt5_connection.py` to verify

🎯 **Your Trading Commands:**
• `/bestmarket` - Analyzes EURUSD & GBPJPY
• `/lotsize GBPJPY` - Position sizing for JPY pair
• `/chart EURUSD` - TradingView analysis

Your MT5-integrated trading co-pilot is ready! 🚀
    """
    
    response = send_message(message)
    print(f"✅ MT5 integration notification sent: {response.status_code}")
