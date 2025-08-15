#!/usr/bin/env python3
"""
Configuration Summary and Validation Script
"""

from config_mt5 import *
import requests

def test_telegram_connection():
    """Test if Telegram bot token and chat ID are working"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getChat"
        params = {"chat_id": TELEGRAM_CHAT_ID}
        response = requests.get(url, params=params)
        
        if response.status_code == 200:
            data = response.json()
            if data.get("ok"):
                chat_info = data.get("result", {})
                print(f"✅ Telegram connection successful!")
                print(f"   Chat: {chat_info.get('first_name', '')} {chat_info.get('last_name', '')}")
                print(f"   Username: @{chat_info.get('username', 'N/A')}")
                return True
        
        print(f"❌ Telegram connection failed: {response.status_code}")
        return False
        
    except Exception as e:
        print(f"❌ Telegram test error: {e}")
        return False

def main():
    print("🔧 **UPDATED MT5 & TELEGRAM CONFIGURATION**\n")
    
    print("📊 **Demo Account Settings:**")
    print(f"   Account Number: {MT5_ACCOUNT}")
    print(f"   Password: {'*' * len(MT5_PASSWORD)}")
    print(f"   Server: {MT5_SERVER}")
    print(f"   Demo Account from MT5_ACCOUNTS: {MT5_ACCOUNTS['demo']['account']}")
    print()
    
    print("🤖 **AI Trading Configuration:**")
    print(f"   AI Trading Enabled: {AI_TRADING_ENABLED}")
    print(f"   High Confidence Threshold: {AI_SETTINGS['high_confidence_threshold']}")
    print(f"   AI Override Enabled: {AI_SETTINGS['enable_ai_override']}")
    print()
    
    print("📱 **Telegram Configuration:**")
    print(f"   Bot Token: {TELEGRAM_BOT_TOKEN[:20]}...")
    print(f"   Chat ID: {TELEGRAM_CHAT_ID}")
    print(f"   Telegram Enabled: {TELEGRAM_CONFIG['enabled']}")
    print()
    
    print("💰 **Risk Management:**")
    print(f"   Risk per Trade: {RISK_MANAGEMENT['risk_percent_per_trade']}%")
    print(f"   Max Daily Risk: {RISK_MANAGEMENT['max_daily_risk']}%")
    print(f"   Max Open Positions: {RISK_MANAGEMENT['max_open_positions']}")
    print()
    
    print("📈 **Trading Settings:**")
    print(f"   Default Symbol: {TRADING_CONFIG['symbol']}")
    print(f"   Available Symbols: {TRADING_CONFIG['symbols']}")
    print(f"   Default Lot Size: {TRADING_CONFIG['default_lot_size']}")
    print(f"   Max Lot Size: {TRADING_CONFIG['max_lot_size']}")
    print()
    
    print("🔍 **Testing Connections:**")
    
    # Test Telegram
    telegram_ok = test_telegram_connection()
    
    print(f"\n📋 **Configuration Status:**")
    print(f"   Telegram: {'✅ Connected' if telegram_ok else '❌ Check token/chat ID'}")
    print(f"   Demo Account: {'⚠️ Please update password & server' if MT5_PASSWORD == 'YOUR_DEMO_PASSWORD' else '✅ Configured'}")
    print(f"   AI Trading: {'⚠️ Disabled (Safe)' if not AI_TRADING_ENABLED else '✅ Enabled'}")
    
    print(f"\n🎯 **Next Steps:**")
    if MT5_PASSWORD == "YOUR_DEMO_PASSWORD":
        print("   1. Replace 'YOUR_DEMO_PASSWORD' with your actual MT5 demo password")
        print("   2. Replace 'YourBroker-DemoServer' with your actual MT5 server name")
        print("   3. Test MT5 connection in your trading bot")
    else:
        print("   1. ✅ Configuration looks good!")
        print("   2. Start your trading bot to test MT5 connection")
        print("   3. Use trade tracking commands in Telegram")
    
    if AI_TRADING_ENABLED:
        print("   ⚠️  AI Trading is ENABLED - bot may place automatic trades!")
    else:
        print("   ✅ AI Trading is DISABLED - safe for testing")

if __name__ == "__main__":
    main()
