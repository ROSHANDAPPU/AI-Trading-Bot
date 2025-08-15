#!/usr/bin/env python3
"""
Real-time Trading Bot with Socket.IO Integration
This enhanced version pushes live data to the Socket.IO dashboard
"""
import asyncio
import json
import time
import requests
from datetime import datetime
import socketio
import threading
from bot import SmartTradingBot
from config import TESTNET_API_KEY, TESTNET_API_SECRET

class SocketIOTradingBot(SmartTradingBot):
    def __init__(self, api_key, api_secret, symbol='BTCUSDT', testnet=True):
        super().__init__(api_key, api_secret, symbol, testnet)
        
        # Socket.IO client to communicate with dashboard
        self.sio = socketio.Client()
        self.dashboard_connected = False
        self.setup_socketio()
        
    def setup_socketio(self):
        """Setup Socket.IO client events"""
        @self.sio.event
        def connect():
            print("📡 Connected to dashboard server via Socket.IO")
            self.dashboard_connected = True
            self.send_initial_data()
            
        @self.sio.event
        def disconnect():
            print("📡 Disconnected from dashboard server")
            self.dashboard_connected = False
            
        @self.sio.on('manual-trade')
        def handle_manual_trade(data):
            """Handle manual trade requests from dashboard"""
            action = data.get('action')
            print(f"🎮 Manual {action} request received from dashboard")
            
            if action == 'buy':
                self.execute_buy_order()
            elif action == 'sell':
                self.execute_sell_order()
            elif action == 'hold':
                self.log_message("📋 Manual HOLD command received")
                
    def connect_to_dashboard(self):
        """Connect to the dashboard server"""
        try:
            self.sio.connect('http://localhost:3001')
        except Exception as e:
            print(f"❌ Failed to connect to dashboard: {e}")
            
    def send_initial_data(self):
        """Send initial bot data to dashboard"""
        if not self.dashboard_connected:
            return
            
        try:
            # Get current balances
            account_info = self.client.get_account()
            usdt_balance = float([asset['free'] for asset in account_info['balances'] if asset['asset'] == 'USDT'][0])
            btc_balance = float([asset['free'] for asset in account_info['balances'] if asset['asset'] == 'BTC'][0])
            
            # Get current price
            ticker = self.client.get_symbol_ticker(symbol=self.symbol)
            current_price = float(ticker['price'])
            
            # Calculate indicators
            df = self.get_market_data()
            indicators = self.calculate_indicators(df)
            
            initial_data = {
                'price': current_price,
                'balance': {'USDT': usdt_balance, 'BTC': btc_balance},
                'indicators': {
                    'rsi': float(indicators['RSI'].iloc[-1]),
                    'sma_10': float(indicators['SMA_10'].iloc[-1]),
                    'sma_20': float(indicators['SMA_20'].iloc[-1]),
                    'bb_upper': float(indicators['BB_Upper'].iloc[-1]),
                    'bb_lower': float(indicators['BB_Lower'].iloc[-1]),
                    'bb_middle': float(indicators['BB_Middle'].iloc[-1]),
                    'macd': float(indicators['MACD'].iloc[-1]),
                    'volume': float(df['volume'].iloc[-1])
                },
                'position': self.current_position,
                'tradeLog': self.recent_logs
            }
            
            self.sio.emit('bot-data-update', initial_data)
            print("📊 Initial data sent to dashboard")
            
        except Exception as e:
            print(f"❌ Error sending initial data: {e}")
            
    def broadcast_real_time_update(self, price, indicators, balance):
        """Send real-time updates to dashboard"""
        if not self.dashboard_connected:
            return
            
        try:
            update_data = {
                'price': price,
                'indicators': indicators,
                'balance': balance,
                'timestamp': datetime.now().isoformat()
            }
            
            self.sio.emit('real-time-update', update_data)
            
        except Exception as e:
            print(f"❌ Error broadcasting update: {e}")
            
    def broadcast_trade_execution(self, trade_type, price, quantity, reason):
        """Send trade execution notification to dashboard"""
        if not self.dashboard_connected:
            return
            
        try:
            trade_data = {
                'type': trade_type,
                'price': price,
                'quantity': quantity,
                'reason': reason,
                'timestamp': datetime.now().isoformat()
            }
            
            self.sio.emit('trade-executed', trade_data)
            print(f"📡 Trade execution broadcast: {trade_type} at ${price}")
            
        except Exception as e:
            print(f"❌ Error broadcasting trade: {e}")
            
    def execute_buy_order(self):
        """Enhanced buy order with Socket.IO notification"""
        try:
            # Get current price and balance
            ticker = self.client.get_symbol_ticker(symbol=self.symbol)
            current_price = float(ticker['price'])
            
            account_info = self.client.get_account()
            usdt_balance = float([asset['free'] for asset in account_info['balances'] if asset['asset'] == 'USDT'][0])
            
            if usdt_balance < 10:  # Minimum balance check
                message = f"❌ Insufficient USDT balance: ${usdt_balance}"
                self.log_message(message)
                return
                
            # Calculate quantity (invest 10% of balance or max $100)
            investment_amount = min(usdt_balance * 0.1, 100)
            quantity = round(investment_amount / current_price, 6)
            
            # Simulate buy order (testnet)
            self.log_message(f"🟢 BUY ORDER: {quantity} BTC at ${current_price}")
            self.log_message(f"💰 Investment: ${investment_amount}")
            
            self.current_position = 'LONG'
            self.entry_price = current_price
            
            # Broadcast to dashboard
            self.broadcast_trade_execution('BUY', current_price, quantity, 'Manual buy order')
            
            # Send desktop notification
            self.send_notification(f"BUY Order Executed: {quantity} BTC at ${current_price}")
            
        except Exception as e:
            error_msg = f"❌ Buy order failed: {str(e)}"
            self.log_message(error_msg)
            print(error_msg)
            
    def execute_sell_order(self):
        """Enhanced sell order with Socket.IO notification"""
        try:
            if self.current_position != 'LONG':
                message = "❌ No long position to sell"
                self.log_message(message)
                return
                
            # Get current price
            ticker = self.client.get_symbol_ticker(symbol=self.symbol)
            current_price = float(ticker['price'])
            
            account_info = self.client.get_account()
            btc_balance = float([asset['free'] for asset in account_info['balances'] if asset['asset'] == 'BTC'][0])
            
            if btc_balance < 0.0001:  # Minimum balance check
                message = f"❌ Insufficient BTC balance: {btc_balance}"
                self.log_message(message)
                return
                
            # Simulate sell order
            quantity = round(btc_balance * 0.9, 6)  # Sell 90% of holdings
            
            self.log_message(f"🔴 SELL ORDER: {quantity} BTC at ${current_price}")
            
            # Calculate profit if we have entry price
            if hasattr(self, 'entry_price') and self.entry_price:
                profit_per_btc = current_price - self.entry_price
                total_profit = profit_per_btc * quantity
                profit_pct = ((current_price - self.entry_price) / self.entry_price) * 100
                self.log_message(f"💰 Profit: ${total_profit:.2f} ({profit_pct:.2f}%)")
                
            self.current_position = None
            
            # Broadcast to dashboard
            self.broadcast_trade_execution('SELL', current_price, quantity, 'Manual sell order')
            
            # Send desktop notification
            self.send_notification(f"SELL Order Executed: {quantity} BTC at ${current_price}")
            
        except Exception as e:
            error_msg = f"❌ Sell order failed: {str(e)}"
            self.log_message(error_msg)
            print(error_msg)
            
    def run_enhanced_cycle(self):
        """Enhanced trading cycle with real-time dashboard updates"""
        try:
            cycle_start = time.time()
            print(f"\n{'='*60}")
            print(f"🤖 Enhanced Trading Cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*60}")
            
            # Get market data and calculate indicators
            df = self.get_market_data()
            indicators = self.calculate_indicators(df)
            current_price = df['close'].iloc[-1]
            
            # Get account balances
            account_info = self.client.get_account()
            usdt_balance = float([asset['free'] for asset in account_info['balances'] if asset['asset'] == 'USDT'][0])
            btc_balance = float([asset['free'] for asset in account_info['balances'] if asset['asset'] == 'BTC'][0])
            
            # Display current status
            print(f"💎 Current {self.symbol} Price: ${current_price:,.2f}")
            
            # Analyze market conditions
            analysis = self.analyze_market_conditions(indicators)
            print(f"📊 Market Analysis: {analysis['action']}")
            print(f"📋 Reason: {analysis['reason']}")
            
            # Display technical indicators
            rsi = indicators['RSI'].iloc[-1]
            sma_10 = indicators['SMA_10'].iloc[-1]
            sma_20 = indicators['SMA_20'].iloc[-1]
            bb_upper = indicators['BB_Upper'].iloc[-1]
            bb_lower = indicators['BB_Lower'].iloc[-1]
            bb_middle = indicators['BB_Middle'].iloc[-1]
            macd = indicators['MACD'].iloc[-1]
            
            print(f"📈 Technical Indicators:")
            print(f"   RSI: {rsi:.1f}")
            print(f"   SMA 10: ${sma_10:.2f}")
            print(f"   SMA 20: ${sma_20:.2f}")
            print(f"   BB Upper: ${bb_upper:.2f}")
            print(f"   BB Lower: ${bb_lower:.2f}")
            print(f"   MACD: {macd:.4f}")
            
            # Prepare data for dashboard broadcast
            indicators_dict = {
                'rsi': float(rsi),
                'sma_10': float(sma_10),
                'sma_20': float(sma_20),
                'bb_upper': float(bb_upper),
                'bb_lower': float(bb_lower),
                'bb_middle': float(bb_middle),
                'macd': float(macd),
                'volume': float(df['volume'].iloc[-1])
            }
            
            balance_dict = {'USDT': usdt_balance, 'BTC': btc_balance}
            
            # Broadcast real-time update to dashboard
            self.broadcast_real_time_update(current_price, indicators_dict, balance_dict)
            
            # Execute trading decision
            if analysis['action'] == 'BUY' and self.current_position != 'LONG':
                self.execute_buy_order()
            elif analysis['action'] == 'SELL' and self.current_position == 'LONG':
                self.execute_sell_order()
            else:
                print(f"⏸️  Action: HOLD - {analysis['reason']}")
                
            # Display current balances and position
            print(f"💰 Balance: USDT: {usdt_balance:.2f}, BTC: {btc_balance:.6f}")
            
            # Log cycle completion
            cycle_time = time.time() - cycle_start
            print(f"⏱️  Cycle completed in {cycle_time:.2f} seconds")
            
        except Exception as e:
            error_msg = f"❌ Cycle error: {str(e)}"
            print(error_msg)
            self.log_message(error_msg)

def main():
    """Main function to run the enhanced Socket.IO trading bot"""
    try:
        print("🚀 Starting Enhanced Smart Trading Bot with Socket.IO")
        print("📡 Real-time dashboard integration enabled")
        print(f"⏰ Running continuous monitoring with Socket.IO updates")
        
        # Initialize the enhanced bot
        bot = SocketIOTradingBot(TESTNET_API_KEY, TESTNET_API_SECRET)
        
        # Connect to dashboard in a separate thread
        def connect_dashboard():
            time.sleep(2)  # Wait for bot to initialize
            bot.connect_to_dashboard()
        
        dashboard_thread = threading.Thread(target=connect_dashboard)
        dashboard_thread.daemon = True
        dashboard_thread.start()
        
        # Run continuous trading cycles
        cycle_count = 0
        while True:
            try:
                cycle_count += 1
                print(f"\n📊 Cycle {cycle_count}")
                bot.run_enhanced_cycle()
                
                print(f"⏳ Waiting 30 seconds until next cycle...")
                time.sleep(30)  # Faster cycles for real-time demo
                
            except KeyboardInterrupt:
                print("\n👋 Shutting down Enhanced Trading Bot...")
                break
            except Exception as e:
                print(f"❌ Unexpected error: {e}")
                print("🔄 Continuing after 30 seconds...")
                time.sleep(30)
                
    except Exception as e:
        print(f"❌ Failed to start bot: {e}")

if __name__ == "__main__":
    main()
