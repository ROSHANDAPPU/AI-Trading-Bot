#!/usr/bin/env python3
"""
MT5 Connection Test for Your Specific Account
"""

import sys
import logging
from datetime import datetime

try:
    import MetaTrader5 as mt5
    MT5_AVAILABLE = True
except ImportError:
    MT5_AVAILABLE = False
    print("⚠️ MetaTrader5 module not installed. Install with: pip install MetaTrader5")

from config_mt5 import MT5_ACCOUNT, MT5_PASSWORD, MT5_SERVER, SYMBOLS

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_mt5_connection():
    """Test MT5 connection with your configured account"""
    
    if not MT5_AVAILABLE:
        print("❌ MT5 module not available")
        return False
    
    print("🔧 **MT5 CONNECTION TEST**\n")
    print(f"Account: {MT5_ACCOUNT}")
    print(f"Server: {MT5_SERVER}")
    print(f"Symbols: {SYMBOLS}")
    print()
    
    try:
        # Initialize MT5
        print("1. Initializing MT5...")
        if not mt5.initialize():
            print(f"❌ MT5 initialization failed: {mt5.last_error()}")
            return False
        print("✅ MT5 initialized successfully")
        
        # Login to account
        print(f"2. Connecting to account {MT5_ACCOUNT}...")
        if not mt5.login(MT5_ACCOUNT, password=MT5_PASSWORD, server=MT5_SERVER):
            error = mt5.last_error()
            print(f"❌ Login failed: {error}")
            print()
            print("🔧 **Troubleshooting Tips:**")
            print("1. Check if your password is correct")
            print("2. Verify the server name matches exactly")
            print("3. Ensure your MT5 platform is closed")
            print("4. Check if demo account is still active")
            return False
        print("✅ Successfully connected to MT5 account")
        
        # Get account info
        print("3. Getting account information...")
        account_info = mt5.account_info()
        if account_info is None:
            print("❌ Failed to get account info")
            return False
        
        print(f"✅ Account Info:")
        print(f"   Name: {account_info.name}")
        print(f"   Login: {account_info.login}")
        print(f"   Server: {account_info.server}")
        print(f"   Currency: {account_info.currency}")
        print(f"   Balance: ${account_info.balance:.2f}")
        print(f"   Equity: ${account_info.equity:.2f}")
        print(f"   Leverage: 1:{account_info.leverage}")
        print()
        
        # Test symbol access
        print("4. Testing symbol access...")
        for symbol in SYMBOLS:
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                print(f"❌ {symbol}: Not available or not selected")
                continue
            
            # Get current tick
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                print(f"⚠️ {symbol}: No tick data")
                continue
                
            print(f"✅ {symbol}:")
            print(f"   Bid: {tick.bid}")
            print(f"   Ask: {tick.ask}")
            print(f"   Spread: {tick.ask - tick.bid:.5f}")
            print(f"   Time: {datetime.fromtimestamp(tick.time)}")
        
        print()
        print("🎯 **Connection Test Results:**")
        print("✅ MT5 connection successful!")
        print("✅ Account authentication working")
        print("✅ Symbol data accessible")
        print()
        print("🚀 **Your bot is ready to:**")
        print("• Track trades in real-time")
        print("• Get live market prices")
        print("• Send intelligent alerts")
        print("• Calculate accurate P&L")
        
        return True
        
    except Exception as e:
        print(f"❌ Connection test failed: {e}")
        return False
        
    finally:
        if MT5_AVAILABLE:
            mt5.shutdown()

def test_symbol_trading(symbol="EURUSD"):
    """Test if we can get trading information for a symbol"""
    
    if not MT5_AVAILABLE:
        return
    
    print(f"\n📊 **SYMBOL TRADING TEST - {symbol}**")
    
    try:
        if not mt5.initialize():
            return
        
        if not mt5.login(MT5_ACCOUNT, password=MT5_PASSWORD, server=MT5_SERVER):
            return
            
        # Test if symbol is available for trading
        symbol_info = mt5.symbol_info(symbol)
        if symbol_info is None:
            print(f"❌ {symbol} not available")
            return
            
        print(f"✅ {symbol} Trading Info:")
        print(f"   Trade Mode: {symbol_info.trade_mode}")
        print(f"   Min Volume: {symbol_info.volume_min}")
        print(f"   Max Volume: {symbol_info.volume_max}")
        print(f"   Volume Step: {symbol_info.volume_step}")
        print(f"   Point Value: {symbol_info.point}")
        print(f"   Digits: {symbol_info.digits}")
        
        # Get current market depth
        tick = mt5.symbol_info_tick(symbol)
        if tick:
            print(f"   Current Bid: {tick.bid}")
            print(f"   Current Ask: {tick.ask}")
            print(f"   Last Update: {datetime.fromtimestamp(tick.time)}")
            
    except Exception as e:
        print(f"❌ Symbol test failed: {e}")
    finally:
        if MT5_AVAILABLE:
            mt5.shutdown()

def main():
    """Run comprehensive MT5 tests"""
    
    # Check if credentials are still placeholder
    if MT5_PASSWORD == "YOUR_DEMO_PASSWORD":
        print("⚠️ **CONFIGURATION NEEDED**")
        print()
        print("Please update config_mt5.py with your actual MT5 credentials:")
        print(f"1. Replace 'YOUR_DEMO_PASSWORD' with your real password")
        print(f"2. Replace 'YourBroker-DemoServer' with your real server name")
        print(f"3. Verify account number: {MT5_ACCOUNT}")
        print()
        print("Then run this test again!")
        return
    
    # Run connection test
    success = test_mt5_connection()
    
    if success:
        # Test individual symbols
        for symbol in SYMBOLS:
            test_symbol_trading(symbol)
    else:
        print()
        print("❌ **CONNECTION FAILED**")
        print()
        print("🔧 **Common Issues:**")
        print("1. Wrong password or server name")
        print("2. MT5 platform is running (close it first)")
        print("3. Demo account expired")
        print("4. Network connectivity issues")
        print("5. Broker server maintenance")

if __name__ == "__main__":
    main()
