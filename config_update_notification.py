#!/usr/bin/env python3
"""
Send configuration update notification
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
🔧 **BOT CONFIGURATION UPDATED!**

📊 **Demo Account Settings:**
• Account: `95423996`
• Server: `YourBroker-DemoServer`
• Status: ⚠️ *Password & server need updating*

🤖 **AI Trading Mode:**
• Status: **DISABLED** (Safe for testing)
• Set `AI_TRADING_ENABLED = True` to enable auto-trading

📱 **Telegram Integration:**
• Bot Token: ✅ Connected
• Chat ID: ✅ `7702961587`
• Alerts: ✅ Enabled

💰 **Risk Management:**
• Risk per trade: **1.0%**
• Max daily risk: **5.0%**
• Max positions: **3**

🎯 **To Complete Setup:**
1. Replace `YOUR_DEMO_PASSWORD` with actual password
2. Replace `YourBroker-DemoServer` with actual server
3. Test MT5 connection
4. Start using `/trade_start` commands!

Your trading co-pilot is ready! 🚀
    """
    
    response = send_message(message)
    print(f"✅ Configuration update sent: {response.status_code}")
