#!/usr/bin/env python3
"""
Test Telegram Integration with Trading Bot
This will test sending various types of alerts
"""

from telegram_alerts import TelegramAlert
from datetime import datetime
import time

def test_all_telegram_features():
    """Test all Telegram alert features"""
    print("🚀 Testing Telegram Integration with Trading Bot")
    print("=" * 60)
    
    # Initialize Telegram alerts
    telegram = TelegramAlert()
    
    if not telegram.enabled:
        print("❌ Telegram alerts are not enabled")
        return False
    
    print(f"✅ Telegram alerts enabled")
    print(f"📱 Bot Token: {telegram.bot_token[:10]}...")
    print(f"💬 Chat ID: {telegram.chat_id}")
    print()
    
    # Test 1: Trade Alert
    print("📊 Test 1: Trade Alert")
    success = telegram.send_trade_alert(
        action="BUY",
        symbol="BTCUSD",
        price=95234.56,
        confidence=0.87,
        ai_prediction="BULLISH",
        lot_size=0.01,
        sl=94500.00,
        tp=96500.00,
        result="EXECUTED"
    )
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    time.sleep(2)
    
    # Test 2: Error Alert
    print("\n🚨 Test 2: Error Alert")
    success = telegram.send_error_alert(
        error_type="Connection Error",
        error_message="Failed to connect to MT5 server",
        details="Server: MetaQuotes-Demo, Error: 10004"
    )
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    time.sleep(2)
    
    # Test 3: Account Alert
    print("\n� Test 3: Account Alert")
    success = telegram.send_account_alert(
        balance=5250.50,
        equity=5312.25,
        margin_level=1250.0,
        positions_count=3
    )
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    time.sleep(2)
    
    # Test 4: Daily Summary
    print("\n📋 Test 4: Daily Summary")
    success = telegram.send_daily_summary(
        trades_today=8,
        total_profit=156.75,
        win_rate=0.75,
        current_positions=2
    )
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    time.sleep(2)
    
    # Test 5: Custom Message
    print("\n🔔 Test 5: Custom Message")
    custom_message = """🎯 *AI Confidence Alert*

High confidence BUY signal detected on EURUSD

📊 *Technical Analysis:*
• RSI: 35.2 (Oversold)
• MACD: Bullish crossover
• Support level confirmed

🤖 *AI Prediction:* 89.2% confidence"""
    
    success = telegram.send_message(custom_message)
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    
    print("\n" + "=" * 60)
    print("🎉 All Telegram alert tests completed!")
    print("📱 Check your Telegram chat for the test messages")
    
    return True

if __name__ == "__main__":
    test_all_telegram_features()
