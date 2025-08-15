import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime
import time

class MT5Connection:
    def __init__(self):
        self.connected = False
        self.account_info = None
        
    def connect_to_mt5(self, account_number, password, server):
        """Connect to MetaTrader 5 with account credentials"""
        try:
            # Initialize MT5 connection
            if not mt5.initialize():
                print("❌ MT5 initialize() failed")
                return False
            
            # Login to account
            if not mt5.login(account_number, password=password, server=server):
                print(f"❌ Connection failed: {mt5.last_error()}")
                mt5.shutdown()
                return False
            
            print(f"✅ Connected to MT5 - Account: {account_number}")
            
            # Get account information
            self.account_info = mt5.account_info()
            if self.account_info is None:
                print("❌ Failed to get account info")
                return False
                
            self.connected = True
            self.display_account_info()
            return True
            
        except Exception as e:
            print(f"❌ Connection error: {e}")
            return False
    
    def display_account_info(self):
        """Display account balance, equity, and margin information"""
        if not self.account_info:
            print("⚠️ No account info available")
            return
            
        print(f"\n💰 Account Information:")
        print(f"   Balance: ${self.account_info.balance:.2f}")
        print(f"   Equity: ${self.account_info.equity:.2f}")
        print(f"   Margin: ${self.account_info.margin:.2f}")
        print(f"   Free Margin: ${self.account_info.margin_free:.2f}")
        print(f"   Margin Level: {self.account_info.margin_level:.2f}%")
        print(f"   Leverage: 1:{self.account_info.leverage}")
        print(f"   Currency: {self.account_info.currency}")
        print(f"   Server: {self.account_info.server}")
        print(f"   Company: {self.account_info.company}")
        
    def get_account_balance(self):
        """Get current account balance"""
        if not self.connected:
            return 0
        
        account_info = mt5.account_info()
        return account_info.balance if account_info else 0
    
    def get_account_equity(self):
        """Get current account equity"""
        if not self.connected:
            return 0
            
        account_info = mt5.account_info()
        return account_info.equity if account_info else 0
    
    def get_margin_level(self):
        """Get current margin level percentage"""
        if not self.connected:
            return 0
            
        account_info = mt5.account_info()
        return account_info.margin_level if account_info else 0
    
    def get_open_positions(self):
        """Get all open positions"""
        if not self.connected:
            return []
            
        positions = mt5.positions_get()
        return positions if positions else []
    
    def get_symbol_info(self, symbol):
        """Get symbol information"""
        if not self.connected:
            return None
            
        return mt5.symbol_info(symbol)
    
    def get_current_price(self, symbol):
        """Get current bid/ask prices for symbol"""
        if not self.connected:
            return None
            
        tick = mt5.symbol_info_tick(symbol)
        if tick:
            return {
                'bid': tick.bid,
                'ask': tick.ask,
                'spread': tick.ask - tick.bid
            }
        return None
    
    def disconnect(self):
        """Disconnect from MT5"""
        if self.connected:
            mt5.shutdown()
            self.connected = False
            print("🔌 Disconnected from MT5")

# Test connection function
def test_connection():
    """Test MT5 connection with demo credentials"""
    mt5_conn = MT5Connection()
    
    # Demo account credentials (replace with actual)
    demo_account = 124853415
    demo_password = "YourPassword"
    demo_server = "OctaFX-Demo"
    
    success = mt5_conn.connect_to_mt5(demo_account, demo_password, demo_server)
    
    if success:
        # Test additional functions
        print("\n📊 Testing additional functions:")
        
        # Test symbol info
        symbol_info = mt5_conn.get_symbol_info("BTCUSD")
        if symbol_info:
            print(f"   Symbol: {symbol_info.name}")
            print(f"   Digits: {symbol_info.digits}")
            print(f"   Spread: {symbol_info.spread}")
        
        # Test current price
        price_info = mt5_conn.get_current_price("BTCUSD")
        if price_info:
            print(f"   Current BID: ${price_info['bid']}")
            print(f"   Current ASK: ${price_info['ask']}")
            print(f"   Spread: {price_info['spread']:.2f}")
        
        # Test open positions
        positions = mt5_conn.get_open_positions()
        print(f"   Open Positions: {len(positions)}")
        
        mt5_conn.disconnect()
    
    return success

if __name__ == "__main__":
    print("🚀 Testing MT5 Connection...")
    test_connection()
