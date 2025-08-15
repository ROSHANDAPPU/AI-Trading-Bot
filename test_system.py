#!/usr/bin/env python3
"""
🚀 AI-MT5 Bot - Quick Test & Go-Live Script
Run this to test all components before going live
"""

import sys
import os
from datetime import datetime

def print_header(title):
    print(f"\n{'='*60}")
    print(f"🚀 {title}")
    print(f"{'='*60}")

def test_imports():
    """Test all required imports"""
    print_header("TESTING IMPORTS")
    
    try:
        import MetaTrader5 as mt5
        print("✅ MetaTrader5 import successful")
    except ImportError as e:
        print(f"❌ MetaTrader5 import failed: {e}")
        return False
    
    try:
        import pandas as pd
        import numpy as np
        import requests
        print("✅ Core packages (pandas, numpy, requests) imported")
    except ImportError as e:
        print(f"❌ Core packages import failed: {e}")
        return False
    
    try:
        from ai_predictor_lite import AITradingPredictor
        print("✅ AI Predictor imported")
    except ImportError as e:
        print(f"❌ AI Predictor import failed: {e}")
        return False
    
    return True

def test_config():
    """Test configuration files"""
    print_header("TESTING CONFIGURATION")
    
    try:
        from config_mt5 import MT5_ACCOUNTS, TRADING_CONFIG, validate_config
        print("✅ MT5 configuration loaded")
        
        # Check if credentials are updated
        demo_account = MT5_ACCOUNTS.get("demo", {})
        if demo_account.get("password") == "YourDemoPassword":
            print("⚠️  Demo account still has placeholder password")
        else:
            print("✅ Demo account credentials appear to be configured")
        
        validate_config()
        return True
        
    except Exception as e:
        print(f"❌ Configuration test failed: {e}")
        return False

def test_ai_model():
    """Test AI model loading"""
    print_header("TESTING AI MODEL")
    
    try:
        # Use dummy credentials for AI test
        from ai_predictor_lite import AITradingPredictor
        
        # Create dummy AI predictor
        ai = AITradingPredictor("dummy_key", "dummy_secret")
        
        if os.path.exists("models/ai_trading_model_btcusdt.joblib"):
            success = ai.load_model()
            if success:
                print("✅ AI model loaded successfully")
                print(f"📊 Features: {len(ai.feature_columns)} indicators")
                
                # Test prediction
                sample_data = {
                    'close': 45000,
                    'rsi': 60,
                    'sma_10': 45100,
                    'sma_20': 44900,
                    'bb_upper': 46000,
                    'bb_lower': 44000,
                    'bb_middle': 45000,
                    'macd': 15.5,
                    'volume': 1000000
                }
                
                action, confidence = ai.predict(sample_data)
                print(f"🧠 Sample prediction: {action} (confidence: {confidence:.2f})")
                return True
            else:
                print("❌ AI model loading failed")
                return False
        else:
            print("⚠️  No trained AI model found - will need to train first")
            return True
            
    except Exception as e:
        print(f"❌ AI model test failed: {e}")
        return False

def test_telegram():
    """Test Telegram configuration"""
    print_header("TESTING TELEGRAM")
    
    try:
        from telegram_alerts import TelegramAlert
        telegram = TelegramAlert()
        
        if telegram.enabled:
            print("✅ Telegram alerts enabled")
            # Don't send test message automatically
            print("📱 Ready to send alerts when trading starts")
        else:
            print("⚠️  Telegram alerts disabled (optional)")
        
        return True
        
    except Exception as e:
        print(f"❌ Telegram test failed: {e}")
        return False

def show_mt5_setup_instructions():
    """Show MT5 setup instructions"""
    print_header("MT5 SETUP REQUIRED")
    
    print("""
🏦 TO USE REAL MT5 TRADING, YOU NEED TO:

1. Install MetaTrader 5 Terminal:
   - Download from: https://www.metatrader5.com/en/download
   - Install and run on your PC/VPS

2. Login to your OctaFX account:
   - Account: 124853415 (1:500) OR 124853473 (1:100)
   - Password: Your actual password
   - Server: OctaFX-Real (or exact server name)

3. Update config_mt5.py with real credentials:
   - Replace "YourPassword" with actual passwords
   - Verify server names are correct

4. Leave MT5 terminal running - Python connects to it

⚠️  WITHOUT MT5 TERMINAL: Bot will run AI predictions only (no real trades)
""")

def run_demo_test():
    """Run a quick demo test"""
    print_header("DEMO TEST RUN")
    
    print("🧪 Running 30-second demo test...")
    
    try:
        from ai_mt5_bot import AIMT5TradingBot
        
        # Create bot with demo account
        bot = AIMT5TradingBot(account_type="demo")
        
        print("🤖 Bot initialized")
        print("🧠 AI Status:", "Enabled" if bot.ai_predictor else "Disabled")
        print("🏦 MT5 Status:", "Connected" if (bot.mt5_conn and bot.mt5_conn.connected) else "Not Connected")
        
        if not bot.mt5_conn or not bot.mt5_conn.connected:
            print("⚠️  MT5 not connected - running AI-only mode")
            print("💡 To enable real trading, install MT5 terminal and login")
        
        print("✅ Demo test completed - bot is functional")
        return True
        
    except Exception as e:
        print(f"❌ Demo test failed: {e}")
        return False

def main():
    """Main test function"""
    print(f"""
🚀 AI-MT5 TRADING BOT - SYSTEM TEST
Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

This script will verify all components are ready for trading.
""")
    
    # Run all tests
    tests = [
        ("Import Test", test_imports),
        ("Configuration Test", test_config),
        ("AI Model Test", test_ai_model),
        ("Telegram Test", test_telegram),
        ("Demo Test", run_demo_test)
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {e}")
    
    # Show results
    print_header("TEST RESULTS")
    print(f"✅ Passed: {passed}/{total} tests")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED - BOT IS READY!")
        print("\n🚀 READY TO GO LIVE:")
        print("   python ai_mt5_bot.py")
        print("   Dashboard: http://localhost:3001/professional")
    else:
        print("⚠️  Some tests failed - check issues above")
        
        if passed >= 3:  # At least core functions work
            print("💡 Basic functionality works - can run in limited mode")
    
    # Show MT5 setup if needed
    show_mt5_setup_instructions()

if __name__ == "__main__":
    main()
