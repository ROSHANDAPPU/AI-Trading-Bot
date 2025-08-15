#!/usr/bin/env python3
"""
🌍 Multi-Symbol AI Trading Bot
Trade BTCUSD, EURUSD, and XAUUSD simultaneously
"""

import time
import json
import asyncio
import threading
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor

# Import our AI and MT5 components
try:
    from ai_predictor_lite import AITradingPredictor
    from config_mt5 import MT5_ACCOUNTS, TRADING_CONFIG, ACTIVE_ACCOUNT, SYMBOLS
    print("✅ Multi-symbol trading components loaded")
except ImportError as e:
    print(f"❌ Import failed: {e}")
    exit(1)

# Import MT5 modules (will work on Windows with MT5 installed)
try:
    from mt5_connect import MT5Connection
    from mt5_trade import MT5Trader
    MT5_AVAILABLE = True
    print("✅ MT5 modules available")
except ImportError:
    MT5_AVAILABLE = False
    print("⚠️ MT5 modules not available (macOS limitation)")

# Import alerts
try:
    from telegram_alerts import TelegramAlert
    TELEGRAM_AVAILABLE = True
except ImportError:
    TELEGRAM_AVAILABLE = False

class MultiSymbolTradingBot:
    def __init__(self):
        print("🌍 Initializing Multi-Symbol AI Trading Bot...")
        
        # Initialize AI predictors for each symbol
        self.ai_predictors = {}
        self.symbol_data = {}
        
        for symbol in SYMBOLS:
            print(f"🧠 Loading AI model for {symbol}...")
            ai = AITradingPredictor("dummy", "dummy")
            if ai.load_model():
                self.ai_predictors[symbol] = ai
                print(f"✅ AI model loaded for {symbol}")
            else:
                print(f"⚠️ Using default AI model for {symbol}")
                self.ai_predictors[symbol] = ai
            
            # Initialize symbol data storage
            self.symbol_data[symbol] = {
                'current_price': 0,
                'last_signal': 'HOLD',
                'confidence': 0,
                'trades_count': 0,
                'signal_history': [],
                'price_history': []
            }
        
        # Initialize MT5 connection
        if MT5_AVAILABLE:
            try:
                self.mt5_conn = MT5Connection()
                account_info = MT5_ACCOUNTS[ACTIVE_ACCOUNT]
                if self.mt5_conn.connect(account_info):
                    self.mt5_trader = MT5Trader(self.mt5_conn)
                    print("✅ MT5 connection established")
                else:
                    self.mt5_trader = None
                    print("⚠️ MT5 connection failed")
            except Exception as e:
                self.mt5_trader = None
                print(f"⚠️ MT5 initialization error: {e}")
        else:
            self.mt5_trader = None
        
        # Initialize Telegram alerts
        if TELEGRAM_AVAILABLE:
            self.telegram = TelegramAlert()
            if self.telegram.enabled:
                print("📱 Telegram alerts enabled")
        
        self.running = True
        
    def get_market_data_mock(self, symbol):
        """Get mock market data (replace with real data source)"""
        import random
        
        # Mock prices for different symbols
        base_prices = {
            'BTCUSD': 115000,
            'EURUSD': 1.0850,
            'XAUUSD': 2650.00
        }
        
        base_price = base_prices.get(symbol, 50000)
        
        # Add some realistic variation
        variation = random.uniform(-0.02, 0.02)  # ±2%
        current_price = base_price * (1 + variation)
        
        # Mock technical indicators
        indicators = {
            'close': current_price,
            'rsi': random.uniform(30, 70),
            'sma_10': current_price * (1 + random.uniform(-0.01, 0.01)),
            'sma_20': current_price * (1 + random.uniform(-0.015, 0.015)),
            'sma_50': current_price * (1 + random.uniform(-0.02, 0.02)),
            'bb_upper': current_price * 1.02,
            'bb_lower': current_price * 0.98,
            'bb_middle': current_price,
            'macd': random.uniform(-50, 50),
            'volume': random.uniform(1000000, 5000000)
        }
        
        # Fill remaining features for AI model
        ai = self.ai_predictors[symbol]
        for feature in ai.feature_columns:
            if feature not in indicators:
                if 'sma' in feature.lower() or 'ema' in feature.lower():
                    indicators[feature] = current_price * (1 + (hash(feature) % 100 - 50) * 0.0001)
                elif 'bb' in feature.lower():
                    indicators[feature] = current_price * (1 + (hash(feature) % 40 - 20) * 0.001)
                elif 'volume' in feature.lower():
                    indicators[feature] = indicators['volume']
                elif 'rsi' in feature.lower() or 'stoch' in feature.lower():
                    indicators[feature] = 50 + (hash(feature) % 40 - 20)
                else:
                    indicators[feature] = 50.0 + (hash(feature) % 20 - 10)
        
        return indicators
    
    def analyze_symbol(self, symbol):
        """Analyze a single symbol and make trading decision"""
        try:
            # Get market data
            market_data = self.get_market_data_mock(symbol)
            if not market_data:
                return
            
            current_price = market_data['close']
            
            # Get AI prediction
            ai = self.ai_predictors[symbol]
            action, confidence = ai.predict(market_data)
            
            # Update symbol data
            symbol_data = self.symbol_data[symbol]
            symbol_data['current_price'] = current_price
            symbol_data['last_signal'] = action
            symbol_data['confidence'] = confidence
            
            # Store history (keep last 100)
            symbol_data['signal_history'].append({
                'timestamp': datetime.now().isoformat(),
                'signal': action,
                'confidence': confidence
            })
            if len(symbol_data['signal_history']) > 100:
                symbol_data['signal_history'] = symbol_data['signal_history'][-100:]
            
            symbol_data['price_history'].append({
                'timestamp': datetime.now().isoformat(),
                'price': current_price
            })
            if len(symbol_data['price_history']) > 100:
                symbol_data['price_history'] = symbol_data['price_history'][-100:]
            
            # Log analysis
            timestamp = datetime.now().strftime('%H:%M:%S')
            price_formatted = f"${current_price:,.4f}" if symbol != 'BTCUSD' else f"${current_price:,.2f}"
            print(f"[{timestamp}] {symbol}: {price_formatted} | 🧠 {action} ({confidence:.2f}) | RSI: {market_data['rsi']:.1f}")
            
            # Execute trade if conditions met
            if confidence > 0.70 and action != "HOLD":
                self.execute_trade(symbol, action, confidence, current_price)
            
        except Exception as e:
            print(f"❌ Analysis error for {symbol}: {e}")
    
    def execute_trade(self, symbol, action, confidence, price):
        """Execute trade for a symbol"""
        try:
            # Check if we should actually trade
            if not self.mt5_trader:
                print(f"   💡 {symbol}: Would {action} at {price} (confidence: {confidence:.1%}) - Demo Mode")
                
                # Send telegram alert anyway
                if TELEGRAM_AVAILABLE and self.telegram.enabled:
                    alert_msg = f"🚨 {symbol} AI Signal: {action} at {price} (Confidence: {confidence:.1%})"
                    self.telegram.send_alert(alert_msg)
                
                self.symbol_data[symbol]['trades_count'] += 1
                return
            
            # Real trading logic (when MT5 is available)
            lot_size = TRADING_CONFIG['default_lot_size']
            
            if action == "BUY":
                result = self.mt5_trader.buy(
                    symbol=symbol,
                    lot=lot_size,
                    comment=f"AI-Buy-{confidence:.2f}"
                )
            elif action == "SELL":
                result = self.mt5_trader.sell(
                    symbol=symbol,
                    lot=lot_size,
                    comment=f"AI-Sell-{confidence:.2f}"
                )
            
            if result and result.get('success'):
                print(f"   ✅ {symbol}: {action} order executed successfully")
                self.symbol_data[symbol]['trades_count'] += 1
                
                # Send success alert
                if TELEGRAM_AVAILABLE and self.telegram.enabled:
                    alert_msg = f"✅ {symbol} Trade Executed: {action} at {price} (Confidence: {confidence:.1%})"
                    self.telegram.send_alert(alert_msg)
            else:
                print(f"   ❌ {symbol}: Trade execution failed")
                
        except Exception as e:
            print(f"   ❌ Trade execution error for {symbol}: {e}")
    
    def update_dashboard_data(self):
        """Update dashboard with multi-symbol data"""
        try:
            dashboard_data = {
                "timestamp": datetime.now().isoformat(),
                "status": "running",
                "mode": "Multi-Symbol AI Trading",
                "active_account": ACTIVE_ACCOUNT,
                "symbols": {}
            }
            
            total_trades = 0
            for symbol in SYMBOLS:
                symbol_info = self.symbol_data[symbol]
                dashboard_data["symbols"][symbol] = {
                    "price": symbol_info['current_price'],
                    "signal": symbol_info['last_signal'],
                    "confidence": symbol_info['confidence'],
                    "trades_count": symbol_info['trades_count'],
                    "price_change": 0  # Could calculate from history
                }
                total_trades += symbol_info['trades_count']
            
            dashboard_data["total_trades"] = total_trades
            dashboard_data["mt5_connected"] = bool(self.mt5_trader)
            
            # Save to dashboard file
            with open("/Users/hilasmic/binance_bot/multi_symbol_data.json", "w") as f:
                json.dump(dashboard_data, f, indent=2)
                
        except Exception as e:
            print(f"⚠️ Dashboard update error: {e}")
    
    def print_status(self):
        """Print current status of all symbols"""
        print("\n" + "="*80)
        print("🌍 MULTI-SYMBOL TRADING BOT STATUS")
        print("="*80)
        
        for symbol in SYMBOLS:
            data = self.symbol_data[symbol]
            price_str = f"${data['current_price']:,.4f}" if symbol != 'BTCUSD' else f"${data['current_price']:,.2f}"
            print(f"{symbol:>8}: {price_str:>12} | {data['last_signal']:>4} ({data['confidence']:.2f}) | Trades: {data['trades_count']:>3}")
        
        print("="*80)
        print(f"🏦 MT5 Status: {'✅ Connected' if self.mt5_trader else '❌ Disconnected'}")
        print(f"📱 Telegram: {'✅ Enabled' if (TELEGRAM_AVAILABLE and hasattr(self, 'telegram') and self.telegram.enabled) else '❌ Disabled'}")
        print(f"⏰ Last Update: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    def run(self):
        """Main trading loop"""
        print(f"""
🌍 MULTI-SYMBOL AI TRADING BOT STARTED
======================================
📊 Symbols: {', '.join(SYMBOLS)}
🏦 Account: {ACTIVE_ACCOUNT}
🧠 AI Models: {len(self.ai_predictors)} loaded
⚡ Analysis Interval: 60 seconds per symbol
🎯 High-confidence threshold: 70%

Press Ctrl+C to stop and see final statistics
======================================
        """)
        
        cycle_count = 0
        
        try:
            while self.running:
                cycle_count += 1
                start_time = time.time()
                
                # Analyze all symbols in parallel
                with ThreadPoolExecutor(max_workers=len(SYMBOLS)) as executor:
                    futures = [executor.submit(self.analyze_symbol, symbol) for symbol in SYMBOLS]
                    
                    # Wait for all analyses to complete
                    for future in futures:
                        future.result()
                
                # Update dashboard
                self.update_dashboard_data()
                
                # Print status every 5 cycles (5 minutes)
                if cycle_count % 5 == 0:
                    self.print_status()
                
                # Wait for next cycle
                elapsed = time.time() - start_time
                sleep_time = max(0, 60 - elapsed)  # 60-second intervals
                
                if sleep_time > 0:
                    time.sleep(sleep_time)
                
        except KeyboardInterrupt:
            print(f"\n🛑 Shutting down Multi-Symbol Trading Bot...")
            self.running = False
            self.print_final_stats()
    
    def print_final_stats(self):
        """Print final trading statistics"""
        print("\n" + "="*80)
        print("🏆 MULTI-SYMBOL TRADING BOT FINAL STATISTICS")
        print("="*80)
        
        total_trades = 0
        for symbol in SYMBOLS:
            data = self.symbol_data[symbol]
            total_trades += data['trades_count']
            
            print(f"\n📊 {symbol} Statistics:")
            print(f"   💰 Final Price: ${data['current_price']:,.4f}")
            print(f"   🎯 Last Signal: {data['last_signal']} ({data['confidence']:.1%})")
            print(f"   📈 Total Trades: {data['trades_count']}")
            print(f"   📋 Signals Generated: {len(data['signal_history'])}")
        
        print(f"\n🎯 Overall Performance:")
        print(f"   🚀 Total Trades: {total_trades}")
        print(f"   🌍 Symbols Traded: {len(SYMBOLS)}")
        print(f"   🧠 AI Models Used: {len(self.ai_predictors)}")
        print(f"   ⏰ Session Duration: {datetime.now().strftime('%H:%M:%S')}")
        
        print("="*80)
        print("✅ Multi-Symbol Trading Bot stopped successfully")

if __name__ == "__main__":
    bot = MultiSymbolTradingBot()
    bot.run()
