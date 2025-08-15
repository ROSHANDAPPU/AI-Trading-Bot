#!/usr/bin/env python3
"""
Final confirmation that trade tracking is live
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
✅ **TRADE TRACKING SYSTEM IS LIVE!**

🤖 Your enhanced trading bot is now running with:

📊 **TRADE COMMANDS ACTIVE**:
• `/trade_start EURUSD 0.1 1.1700 1.1800` - Start tracking
• `/trade_list` - View all trades
• `/trade_status TRADE_ID` - Get details  
• `/trade_close TRADE_ID` - Close trade
• `/trade_edit TRADE_ID sl=1.1650` - Edit levels

🔄 **24/7 MONITORING ENABLED**:
• Price updates every 10 seconds
• Instant TP/SL hit alerts
• Smart profit warnings
• Real-time P&L tracking

🎯 **TEST IT NOW**:
Try: `/trade_start EURUSD 0.1 1.1700 1.1800`

Bot will automatically:
- Detect it's a BUY trade
- Start monitoring price
- Alert you at 80% to TP
- Notify when TP/SL hit

Your trading co-pilot is ready! 🚀
    """
    
    response = send_message(message)
    print(f"✅ Sent final confirmation: {response.status_code}")
