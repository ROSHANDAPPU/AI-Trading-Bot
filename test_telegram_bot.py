#!/usr/bin/env python3
"""
Quick test of the Telegram Trading Bot
"""

import asyncio
import sys
import os

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

async def test_telegram_trading_bot():
    """Test the Telegram Trading Bot"""
    try:
        from telegram_trading_bot import TelegramTradingBot
        from config_mt5 import TELEGRAM_CONFIG
        
        print("🤖 Testing Telegram Trading Bot...")
        
        # Initialize bot
        bot = TelegramTradingBot(
            bot_token=TELEGRAM_CONFIG['bot_token'],
            chat_id=TELEGRAM_CONFIG['chat_id']
        )
        
        print(f"✅ Bot initialized with Chat ID: {TELEGRAM_CONFIG['chat_id']}")
        
        # Send test message
        print("📤 Sending test message...")
        message = """🎉 *Trading Bot Test Message*

✅ Telegram Trading Bot is *ONLINE*
🤖 Bot: @AtlasTraderAIBot
📱 Ready to receive trading commands!

Available commands:
• `/status` - Check bot status
• `/balance` - View account balance
• `/positions` - Show open positions
• `/help` - Show all commands"""

        success = await bot.send_message(message)
        
        if success:
            print("✅ Test message sent successfully!")
            return True
        else:
            print("❌ Failed to send test message")
            return False
            
    except Exception as e:
        print(f"❌ Error testing trading bot: {e}")
        return False

if __name__ == "__main__":
    print("=" * 50)
    print("🚀 TELEGRAM TRADING BOT TEST")
    print("=" * 50)
    
    # Run the async test
    result = asyncio.run(test_telegram_trading_bot())
    
    if result:
        print("\n" + "=" * 50)
        print("🎉 TELEGRAM TRADING BOT IS READY!")
        print("✅ You can now use trading commands")
        print("=" * 50)
    else:
        print("\n❌ Test failed")
