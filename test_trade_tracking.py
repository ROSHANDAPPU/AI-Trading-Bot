#!/usr/bin/env python3
"""
Test script for the new trade tracking system
"""

import requests
import json

# Telegram config
BOT_TOKEN = "7675952899:AAGmu57n6e6TlVz2iCyXjJ0US9yZJZRnNRs"
CHAT_ID = "7702961587"

def send_message(text):
    """Send message via Telegram"""
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"
    data = {
        "chat_id": CHAT_ID,
        "text": text,
        "parse_mode": "Markdown"
    }
    
    try:
        response = requests.post(url, data=data)
        print(f"Response status: {response.status_code}")
        print(f"Response text: {response.text}")
        if response.status_code == 200:
            print("✅ Message sent successfully")
            return True
        else:
            print(f"❌ Error: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Error sending message: {e}")
        return False

if __name__ == "__main__":
    message = """
🚀 **TRADE TRACKING SYSTEM READY!**

Your enhanced trading bot now includes:

📊 **NEW TRADE TRACKING COMMANDS**:
• `/trade_start EURUSD 0.12 1.2750 1.2900` - Start tracking
• `/trade_list` - View all active trades  
• `/trade_status TRADE_ID` - Detailed status
• `/trade_close TRADE_ID` - Close tracked trade
• `/trade_edit TRADE_ID sl=1.2750 tp=1.2900` - Edit levels

🤖 **24/7 MONITORING**:
• Real-time price alerts
• TP/SL hit notifications  
• Profit opportunity warnings
• Risk management alerts

🎯 **INTELLIGENT FEATURES**:
• Auto-detects trade direction
• Calculates P&L in real-time
• Tracks max profit/drawdown
• Smart alert filtering

**Try it now**: `/trade_start EURUSD 0.1 1.1700 1.1800`

Your trading co-pilot is ready! 🎯
    """
    
    send_message(message)
