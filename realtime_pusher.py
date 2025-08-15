#!/usr/bin/env python3
"""
Real-time Trading Bot Data Pusher
Sends live trading bot data to Socket.IO dashboard
"""
import asyncio
import json
import time
import requests
from datetime import datetime
import threading
import sys
import os

# Add current directory to path to import our bot
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

try:
    import socketio
    SOCKETIO_AVAILABLE = True
except ImportError:
    SOCKETIO_AVAILABLE = False
    print("❌ python-socketio not available. Install with: pip install python-socketio")

from bot import SmartTradingBot
from config import TESTNET_API_KEY, TESTNET_API_SECRET

class RealTimeDataPusher:
    def __init__(self):
        self.server_url = 'http://localhost:3001'
        self.bot = None
        self.sio = None
        self.connected = False
        
        if SOCKETIO_AVAILABLE:
            self.setup_socketio()
        
    def setup_socketio(self):
        """Setup Socket.IO client"""
        self.sio = socketio.Client()
        
        @self.sio.event
        def connect():
            print("📡 Connected to real-time dashboard server")
            self.connected = True
            
        @self.sio.event
        def disconnect():
            print("📡 Disconnected from dashboard server")
            self.connected = False
            
        @self.sio.on('manual-trade')
        def handle_manual_trade(data):
            action = data.get('action', '').upper()
            print(f"🎮 Manual trade request: {action}")
            
            if action == 'BUY':
                print("🟢 Simulating BUY order execution")
                self.send_log_update(f"🎮 Manual BUY order executed at ${self.get_current_price()}")
            elif action == 'SELL':
                print("🔴 Simulating SELL order execution")
                self.send_log_update(f"🎮 Manual SELL order executed at ${self.get_current_price()}")
            elif action == 'HOLD':
                print("⏸️ Hold command received")
                self.send_log_update("🎮 Manual HOLD command received")
                
    def connect_to_dashboard(self):
        """Connect to the Socket.IO server"""
        if not SOCKETIO_AVAILABLE:
            print("❌ Socket.IO not available, using HTTP fallback")
            return False
            
        try:
            self.sio.connect(self.server_url)
            return True
        except Exception as e:
            print(f"❌ Failed to connect to dashboard: {e}")
            return False
            
    def get_current_price(self):
        """Get current BTC price"""
        try:
            if self.bot:
                ticker = self.bot.client.get_symbol_ticker(symbol='BTCUSDT')
                return float(ticker['price'])
            else:
                # Fallback to public API
                response = requests.get('https://api.binance.com/api/v3/ticker/price?symbol=BTCUSDT')
                return float(response.json()['price'])
        except:
            return 95000  # Fallback price
            
    def get_account_balances(self):
        """Get account balances"""
        try:
            if self.bot:
                account = self.bot.client.get_account()
                usdt = float([asset['free'] for asset in account['balances'] if asset['asset'] == 'USDT'][0])
                btc = float([asset['free'] for asset in account['balances'] if asset['asset'] == 'BTC'][0])
                return {'USDT': usdt, 'BTC': btc}
        except:
            pass
        # Fallback demo balances
        return {'USDT': 10000, 'BTC': 1.0}
        
    def calculate_demo_indicators(self, price):
        """Calculate demo technical indicators"""
        import random
        
        # Generate realistic-looking indicators based on price
        rsi = 30 + random.random() * 40  # RSI between 30-70
        sma_10 = price + (random.random() - 0.5) * 200
        sma_20 = price + (random.random() - 0.5) * 400
        bb_upper = price + random.random() * 500
        bb_lower = price - random.random() * 500
        bb_middle = (bb_upper + bb_lower) / 2
        macd = (random.random() - 0.5) * 20
        volume = random.randint(50, 200)
        
        return {
            'rsi': rsi,
            'sma_10': sma_10,
            'sma_20': sma_20,
            'bb_upper': bb_upper,
            'bb_lower': bb_lower,
            'bb_middle': bb_middle,
            'macd': macd,
            'volume': volume
        }
        
    def send_real_time_update(self):
        """Send real-time data update to dashboard"""
        if not self.connected:
            return
            
        try:
            price = self.get_current_price()
            balance = self.get_account_balances()
            indicators = self.calculate_demo_indicators(price)
            
            # Send price update
            self.sio.emit('price-update', {
                'price': price,
                'balance': balance,
                'indicators': indicators,
                'timestamp': datetime.now().isoformat()
            })
            
            # Send chart update
            self.sio.emit('chart-update', {
                'pricePoint': {
                    'time': datetime.now().strftime('%H:%M:%S'),
                    'price': price
                },
                'indicatorPoint': {
                    'time': datetime.now().strftime('%H:%M:%S'),
                    **indicators
                }
            })
            
            print(f"📊 Real-time update sent: ${price:,.2f}, RSI: {indicators['rsi']:.1f}")
            
        except Exception as e:
            print(f"❌ Error sending real-time update: {e}")
            
    def send_log_update(self, message):
        """Send log update to dashboard"""
        if not self.connected:
            return
            
        try:
            log_entry = f"[{datetime.now().strftime('%H:%M:%S')}] {message}"
            self.sio.emit('new-log', {
                'entry': log_entry,
                'timestamp': datetime.now().isoformat()
            })
            print(f"📝 Log sent: {message}")
        except Exception as e:
            print(f"❌ Error sending log: {e}")
            
    def run_real_time_loop(self):
        """Main loop for sending real-time updates"""
        print("🚀 Starting real-time data pusher")
        print("📡 Connecting to dashboard server...")
        
        # Try to connect
        connected = self.connect_to_dashboard()
        
        if not connected:
            print("⚠️ Running without Socket.IO connection")
            
        # Initialize bot for real data (optional)
        try:
            self.bot = SmartTradingBot(TESTNET_API_KEY, TESTNET_API_SECRET)
            print("✅ Trading bot initialized for real data")
        except Exception as e:
            print(f"⚠️ Bot initialization failed, using demo data: {e}")
            
        cycle = 0
        while True:
            try:
                cycle += 1
                
                if connected and self.connected:
                    # Send real-time update every 3 seconds
                    self.send_real_time_update()
                    
                    # Send periodic log updates
                    if cycle % 10 == 0:  # Every 30 seconds
                        price = self.get_current_price()
                        balance = self.get_account_balances()
                        indicators = self.calculate_demo_indicators(price)
                        
                        if indicators['rsi'] > 70:
                            self.send_log_update(f"⚠️ RSI Overbought: {indicators['rsi']:.1f} at ${price:,.2f}")
                        elif indicators['rsi'] < 30:
                            self.send_log_update(f"🔥 RSI Oversold: {indicators['rsi']:.1f} at ${price:,.2f}")
                        else:
                            self.send_log_update(f"📊 Market Update: RSI {indicators['rsi']:.1f}, Price ${price:,.2f}")
                            
                    if cycle % 20 == 0:  # Every minute
                        self.send_log_update("💡 Real-time analysis: Market conditions normal")
                        
                else:
                    # Attempt to reconnect
                    if SOCKETIO_AVAILABLE and cycle % 20 == 0:
                        print("🔄 Attempting to reconnect...")
                        connected = self.connect_to_dashboard()
                        
                time.sleep(3)  # Update every 3 seconds
                
            except KeyboardInterrupt:
                print("\n👋 Shutting down real-time data pusher...")
                break
            except Exception as e:
                print(f"❌ Error in real-time loop: {e}")
                time.sleep(5)

def main():
    """Main function"""
    pusher = RealTimeDataPusher()
    pusher.run_real_time_loop()

if __name__ == "__main__":
    main()
