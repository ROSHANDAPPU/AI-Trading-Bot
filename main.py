#!/usr/bin/env python3
"""
Main Trading Bot Launcher
Starts the AI-MT5 trading bot with Telegram integration
"""

import os
import sys
from datetime import datetime

def check_dependencies():
    """Check if all required dependencies are available"""
    missing_deps = []
    
    # Check MT5 dependencies
    try:
        import MetaTrader5 as mt5
    except ImportError:
        missing_deps.append("MetaTrader5 (pip install MetaTrader5)")
    
    # Check other dependencies
    required_modules = [
        'pandas', 'numpy', 'requests', 'binance'
    ]
    
    for module in required_modules:
        try:
            __import__(module)
        except ImportError:
            missing_deps.append(f"{module} (pip install {module})")
    
    if missing_deps:
        print("❌ Missing dependencies:")
        for dep in missing_deps:
            print(f"   • {dep}")
        return False
    
    print("✅ All dependencies available")
    return True

def start_trading_bot():
    """Start the main trading bot"""
    print("=" * 60)
    print("🚀 STARTING AI-MT5 TRADING BOT")
    print("=" * 60)
    print(f"🕐 Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Cannot start bot due to missing dependencies")
        return False
    
    try:
        # Import and start the bot
        from ai_mt5_bot import AIMT5TradingBot
        
        print("\n🤖 Initializing AI-MT5 Trading Bot...")
        
        # Start with demo account for safety (change to "auto" for production)
        bot = AIMT5TradingBot(account_type="demo")
        
        print("\n📊 Bot Configuration:")
        print(f"   Account Type: {bot.account_type}")
        print(f"   MT5 Connected: {bot.mt5_conn.connected if bot.mt5_conn else False}")
        print(f"   AI Available: {bot.ai_predictor is not None}")
        print(f"   Telegram Enabled: {bot.telegram.enabled}")
        
        if not bot.mt5_conn or not bot.mt5_conn.connected:
            print("\n❌ MT5 not connected. Please check:")
            print("   • MetaTrader 5 is installed and running")
            print("   • Account credentials in config_mt5.py are correct")
            print("   • Demo account password is set correctly")
            return False
        
        print("\n🎯 Starting trading loop...")
        print("   • Press Ctrl+C to stop the bot safely")
        print("   • Check Telegram for real-time alerts")
        print("   • Monitor the dashboard at http://localhost:3001")
        print("\n" + "=" * 60)
        
        # Start trading (run for a long time with 1-minute intervals)
        bot.start_trading(cycles=1440, delay=60)  # 24 hours of trading
        
    except KeyboardInterrupt:
        print("\n🛑 Bot stopped by user (Ctrl+C)")
        return True
    except ImportError as e:
        print(f"\n❌ Import error: {e}")
        print("Make sure all required files are present:")
        print("   • ai_mt5_bot.py")
        print("   • config_mt5.py") 
        print("   • mt5_connect.py")
        print("   • mt5_trade.py")
        print("   • telegram_alerts.py")
        return False
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        return False

def show_help():
    """Show help information"""
    print("🤖 AI-MT5 Trading Bot Launcher")
    print("=" * 40)
    print("\nUsage:")
    print("   python main.py              - Start the trading bot")
    print("   python main.py --help       - Show this help")
    print("   python main.py --test       - Run test mode")
    print("\nBefore starting:")
    print("   1. Make sure MetaTrader 5 is running")
    print("   2. Check config_mt5.py settings")
    print("   3. Verify Telegram bot token and chat ID")
    print("   4. Start the dashboard server (node server.js)")
    print("\nMonitoring:")
    print("   • Telegram: @AtlasTraderAIBot")
    print("   • Dashboard: http://localhost:3001")
    print("   • Logs: Check terminal output")

def run_test_mode():
    """Run the bot in test mode"""
    print("🧪 Running AI-MT5 Trading Bot in TEST MODE")
    print("=" * 50)
    
    try:
        from ai_mt5_bot import test_ai_mt5_bot
        test_ai_mt5_bot()
    except Exception as e:
        print(f"❌ Test failed: {e}")

if __name__ == "__main__":
    # Parse command line arguments
    if len(sys.argv) > 1:
        if sys.argv[1] == "--help" or sys.argv[1] == "-h":
            show_help()
            sys.exit(0)
        elif sys.argv[1] == "--test":
            run_test_mode()
            sys.exit(0)
    
    # Start the bot
    success = start_trading_bot()
    sys.exit(0 if success else 1)
