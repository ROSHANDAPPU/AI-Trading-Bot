#!/usr/bin/env python3
"""
Test Telegram Bot Configuration
Tests if the bot token and chat ID are working correctly
"""

import requests
from config_mt5 import TELEGRAM_CONFIG

def test_telegram_connection():
    """Test if Telegram bot credentials are working"""
    print("🤖 Testing Telegram Bot Connection...")
    print(f"   Bot Token: {TELEGRAM_CONFIG['bot_token'][:10]}...")
    print(f"   Chat ID: {TELEGRAM_CONFIG['chat_id']}")
    print(f"   Enabled: {TELEGRAM_CONFIG['enabled']}")
    
    if not TELEGRAM_CONFIG['enabled']:
        print("❌ Telegram is disabled in config")
        return False
    
    bot_token = TELEGRAM_CONFIG['bot_token']
    chat_id = TELEGRAM_CONFIG['chat_id']
    
    # Test 1: Get bot info
    try:
        url = f"https://api.telegram.org/bot{bot_token}/getMe"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        bot_info = response.json()
        
        if bot_info['ok']:
            print(f"✅ Bot Info: @{bot_info['result']['username']} ({bot_info['result']['first_name']})")
        else:
            print(f"❌ Bot Token Invalid: {bot_info}")
            return False
            
    except Exception as e:
        print(f"❌ Failed to get bot info: {e}")
        return False
    
    # Test 2: Send test message
    try:
        url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
        data = {
            "chat_id": chat_id,
            "text": "🚀 Trading Bot Test Message\n\n✅ Connection successful!\n📈 Ready for trading alerts",
            "parse_mode": "Markdown"
        }
        
        response = requests.post(url, data=data, timeout=10)
        response.raise_for_status()
        result = response.json()
        
        if result['ok']:
            print("✅ Test message sent successfully!")
            print(f"   Message ID: {result['result']['message_id']}")
            return True
        else:
            print(f"❌ Failed to send message: {result}")
            return False
            
    except Exception as e:
        print(f"❌ Failed to send test message: {e}")
        return False

def test_telegram_alerts():
    """Test the TelegramAlert class"""
    print("\n📱 Testing TelegramAlert Class...")
    
    try:
        from telegram_alerts import TelegramAlert
        
        alert = TelegramAlert()
        
        if not alert.enabled:
            print("❌ TelegramAlert class reports disabled")
            return False
        
        # Send a test trade alert
        success = alert.send_trade_alert(
            action="BUY",
            symbol="BTCUSD",
            price=95000.00,
            confidence=0.85,
            ai_prediction="BULLISH",
            lot_size=0.01,
            sl=94500.00,
            tp=96000.00,
            result="EXECUTED"
        )
        
        if success:
            print("✅ Trade alert sent successfully!")
        else:
            print("❌ Failed to send trade alert")
            
        return success
        
    except Exception as e:
        print(f"❌ TelegramAlert test failed: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🔧 TELEGRAM BOT CONFIGURATION TEST")
    print("=" * 50)
    
    # Test basic connection
    connection_ok = test_telegram_connection()
    
    if connection_ok:
        # Test alerts class
        alerts_ok = test_telegram_alerts()
        
        if alerts_ok:
            print("\n" + "=" * 50)
            print("🎉 ALL TESTS PASSED!")
            print("✅ Telegram bot is ready for trading alerts")
            print("=" * 50)
        else:
            print("\n❌ Alerts test failed")
    else:
        print("\n❌ Connection test failed")
        print("📝 Please check your bot token and chat ID")
