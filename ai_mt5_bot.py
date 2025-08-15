import pandas as pd
import numpy as np
import time
import json
import os
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Import AI and MT5 modules
try:
    from ai_predictor_lite import AITradingPredictor
    AI_AVAILABLE = True
except ImportError:
    AI_AVAILABLE = False
    print("⚠️ AI Predictor not available")

try:
    from mt5_connect import MT5Connection
    from mt5_trade import MT5Trader
    from config_mt5 import (MT5_ACCOUNTS, TRADING_CONFIG, RISK_MANAGEMENT, 
                           AI_SETTINGS, get_recommended_account)
    from telegram_alerts import TelegramAlert
    MT5_AVAILABLE = True
    print("✅ MT5 modules loaded successfully")
except ImportError as e:
    MT5_AVAILABLE = False
    print(f"⚠️ MT5 modules not available: {e}")

# Binance imports for market data (fallback)
try:
    from binance.client import Client
    import config
    BINANCE_AVAILABLE = True
except ImportError:
    BINANCE_AVAILABLE = False
    print("⚠️ Binance modules not available")

class AIMT5TradingBot:
    def __init__(self, account_type="auto"):
        """
        Initialize AI-powered MT5 trading bot
        account_type: "auto", "high_leverage", "low_leverage", "demo"
        """
        self.account_type = account_type
        self.mt5_conn = None
        self.mt5_trader = None
        self.ai_predictor = None
        self.telegram = TelegramAlert()
        
        # Trading state
        self.is_trading = False
        self.current_positions = []
        self.daily_trades = 0
        self.daily_profit = 0.0
        self.last_trade_time = None
        
        # Initialize components
        self.initialize_components()
        
    def initialize_components(self):
        """Initialize all bot components"""
        print("🚀 Initializing AI-MT5 Trading Bot...")
        
        # Initialize MT5 connection
        if MT5_AVAILABLE:
            self.initialize_mt5_connection()
        
        # Initialize AI predictor
        if AI_AVAILABLE and BINANCE_AVAILABLE:
            self.initialize_ai_predictor()
        
        # Send startup alert
        if self.telegram.enabled:
            ai_status = "Enabled" if self.ai_predictor else "Disabled"
            account_info = self.account_type if self.mt5_conn and self.mt5_conn.connected else "Not Connected"
            self.telegram.send_startup_alert("v2.0", ai_status, account_info)
    
    def initialize_mt5_connection(self):
        """Initialize MT5 connection with automatic account selection"""
        try:
            self.mt5_conn = MT5Connection()
            
            # Auto-select account if needed
            if self.account_type == "auto":
                # For demo, we'll try to determine best account
                # In production, you'd use actual balance
                demo_balance = 1000  # Assume demo balance
                self.account_type = get_recommended_account(demo_balance)
                print(f"🎯 Auto-selected account type: {self.account_type}")
            
            # Get account credentials
            if self.account_type not in MT5_ACCOUNTS:
                raise ValueError(f"Unknown account type: {self.account_type}")
            
            account_info = MT5_ACCOUNTS[self.account_type]
            
            # Connect to MT5
            success = self.mt5_conn.connect_to_mt5(
                account_info["account"],
                account_info["password"], 
                account_info["server"]
            )
            
            if success:
                self.mt5_trader = MT5Trader(self.mt5_conn)
                print("✅ MT5 connection established")
                
                # Send account status alert
                balance = self.mt5_conn.get_account_balance()
                equity = self.mt5_conn.get_account_equity()
                margin_level = self.mt5_conn.get_margin_level()
                positions = len(self.mt5_conn.get_open_positions())
                
                if self.telegram.enabled:
                    self.telegram.send_account_alert(balance, equity, margin_level, positions)
            else:
                print("❌ Failed to connect to MT5")
                
        except Exception as e:
            print(f"❌ MT5 initialization error: {e}")
            if self.telegram.enabled:
                self.telegram.send_error_alert("MT5 Connection", str(e))
    
    def initialize_ai_predictor(self):
        """Initialize AI predictor with Binance data"""
        try:
            # Use Binance for market data (since we have it working)
            api_key = config.TESTNET_API_KEY
            api_secret = config.TESTNET_API_SECRET
            
            self.ai_predictor = AITradingPredictor(api_key, api_secret, symbol='BTCUSDT')
            
            if self.ai_predictor.load_model():
                print("🧠 AI Model loaded successfully")
            else:
                print("⚠️ No pre-trained AI model found")
                
        except Exception as e:
            print(f"❌ AI initialization error: {e}")
            self.ai_predictor = None
    
    def get_market_data(self):
        """Get current market data for analysis"""
        try:
            if not self.mt5_conn or not self.mt5_conn.connected:
                return None
            
            symbol = TRADING_CONFIG["symbol"]
            
            # Get current price from MT5
            price_info = self.mt5_conn.get_current_price(symbol)
            if not price_info:
                return None
            
            # For now, return basic data
            # In production, you'd fetch historical data from MT5
            current_price = (price_info['bid'] + price_info['ask']) / 2
            
            return {
                'price': current_price,
                'bid': price_info['bid'],
                'ask': price_info['ask'],
                'spread': price_info['spread'],
                'timestamp': datetime.now()
            }
            
        except Exception as e:
            print(f"❌ Error getting market data: {e}")
            return None
    
    def analyze_market_with_ai(self):
        """Analyze market using AI prediction"""
        try:
            if not self.ai_predictor:
                return None, 0.0
            
            # Get market data (for now using dummy data)
            # In production, you'd calculate real technical indicators
            sample_data = {
                'close': 45000,  # Current BTC price
                'rsi': 55,
                'sma_10': 45100,
                'sma_20': 44900,
                'bb_upper': 46000,
                'bb_lower': 44000,
                'bb_middle': 45000,
                'macd': 15.5,
                'volume': 1000000
            }
            
            # Get AI prediction
            action, confidence = self.ai_predictor.predict(sample_data)
            
            print(f"🧠 AI Analysis: {action} (Confidence: {confidence:.2f})")
            return action, confidence
            
        except Exception as e:
            print(f"❌ AI analysis error: {e}")
            return None, 0.0
    
    def should_place_trade(self, ai_action, ai_confidence):
        """Determine if trade should be placed based on AI and risk management"""
        try:
            # Check if MT5 is connected
            if not self.mt5_conn or not self.mt5_conn.connected:
                return False, "MT5 not connected"
            
            # Check if AI prediction is valid
            if not ai_action or ai_action == "HOLD":
                return False, "AI recommends HOLD"
            
            # Check confidence threshold
            min_confidence = AI_SETTINGS["high_confidence_threshold"]
            if ai_confidence < min_confidence:
                return False, f"AI confidence {ai_confidence:.2f} below threshold {min_confidence}"
            
            # Check risk management
            positions = self.mt5_trader.get_position_info()
            if len(positions) >= RISK_MANAGEMENT["max_open_positions"]:
                return False, "Maximum positions reached"
            
            # Check margin level
            margin_level = self.mt5_conn.get_margin_level()
            min_margin = RISK_MANAGEMENT["min_margin_level"]
            if margin_level < min_margin:
                return False, f"Margin level {margin_level:.1f}% too low"
            
            # Check daily trades limit (simple check)
            if self.daily_trades >= 10:  # Max 10 trades per day
                return False, "Daily trade limit reached"
            
            return True, "All checks passed"
            
        except Exception as e:
            print(f"❌ Trade validation error: {e}")
            return False, f"Validation error: {e}"
    
    def execute_trade(self, action, ai_confidence):
        """Execute trade based on AI decision"""
        try:
            if not self.mt5_trader:
                return False, "MT5 trader not available"
            
            symbol = TRADING_CONFIG["symbol"]
            
            # Calculate lot size based on risk management
            lot_size = self.mt5_trader.calculate_lot_size(
                symbol,
                risk_percent=RISK_MANAGEMENT["risk_percent_per_trade"],
                sl_points=TRADING_CONFIG["stop_loss_points"]
            )
            
            # Adjust lot size based on AI confidence
            if ai_confidence > 0.8:
                lot_size *= 1.5  # Increase size for high confidence
            
            # Ensure within limits
            lot_size = min(lot_size, TRADING_CONFIG["max_lot_size"])
            lot_size = max(lot_size, TRADING_CONFIG["min_lot_size"])
            
            sl_points = TRADING_CONFIG["stop_loss_points"]
            tp_points = TRADING_CONFIG["take_profit_points"]
            
            # Adjust SL/TP based on AI confidence
            if ai_confidence > 0.8:
                tp_points = int(tp_points * AI_SETTINGS["ai_stop_loss_multiplier"])
            
            # Get current price for alert
            market_data = self.get_market_data()
            current_price = market_data['price'] if market_data else 0
            
            # Execute trade
            if action == "BUY":
                result = self.mt5_trader.place_buy_order(symbol, lot_size, sl_points, tp_points)
            elif action == "SELL":
                result = self.mt5_trader.place_sell_order(symbol, lot_size, sl_points, tp_points)
            else:
                return False, f"Invalid action: {action}"
            
            # Send trade alert
            if self.telegram.enabled:
                self.telegram.send_trade_alert(
                    action=action,
                    symbol=symbol,
                    price=current_price,
                    confidence=ai_confidence,
                    ai_prediction=action,
                    lot_size=lot_size,
                    sl=sl_points,
                    tp=tp_points,
                    result=result
                )
            
            # Update statistics
            if result.get("success"):
                self.daily_trades += 1
                self.last_trade_time = datetime.now()
                
                print(f"✅ {action} order executed successfully")
                print(f"   Ticket: {result.get('ticket')}")
                print(f"   Price: ${result.get('price', 0):.2f}")
                print(f"   Lot Size: {lot_size}")
                return True, result.get("message", "Trade executed")
            else:
                error_msg = result.get("message", "Unknown error")
                print(f"❌ Trade execution failed: {error_msg}")
                
                # Send error alert
                if self.telegram.enabled:
                    self.telegram.send_error_alert("Trade Execution", error_msg)
                
                return False, error_msg
                
        except Exception as e:
            error_msg = f"Trade execution error: {e}"
            print(f"❌ {error_msg}")
            
            if self.telegram.enabled:
                self.telegram.send_error_alert("Trade Execution Exception", str(e))
            
            return False, error_msg
    
    def run_trading_cycle(self):
        """Run one complete trading cycle"""
        try:
            print(f"\n{'='*60}")
            print(f"🤖 AI-MT5 Trading Cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"{'='*60}")
            
            # Get market data
            market_data = self.get_market_data()
            if not market_data:
                print("⚠️ Failed to get market data")
                return
            
            print(f"💎 {TRADING_CONFIG['symbol']} Price: ${market_data['price']:.2f}")
            print(f"📊 Spread: {market_data['spread']:.2f}")
            
            # Get AI analysis
            ai_action, ai_confidence = self.analyze_market_with_ai()
            
            if ai_action:
                confidence_emoji = "🔥" if ai_confidence > 0.7 else "💪" if ai_confidence > 0.5 else "🤔"
                print(f"🧠 AI Prediction: {ai_action} {confidence_emoji} (Confidence: {ai_confidence:.2f})")
                
                # Check if should trade
                should_trade, reason = self.should_place_trade(ai_action, ai_confidence)
                print(f"⚖️  Trade Decision: {reason}")
                
                if should_trade:
                    # Execute trade
                    success, message = self.execute_trade(ai_action, ai_confidence)
                    if success:
                        print(f"🎯 Trade Status: {message}")
                    else:
                        print(f"❌ Trade Failed: {message}")
                else:
                    print(f"⏸️  Action: HOLD - {reason}")
            
            # Display account status
            if self.mt5_conn and self.mt5_conn.connected:
                balance = self.mt5_conn.get_account_balance()
                equity = self.mt5_conn.get_account_equity()
                margin_level = self.mt5_conn.get_margin_level()
                positions = self.mt5_trader.get_position_info() if self.mt5_trader else []
                
                print(f"💰 Account: Balance: ${balance:.2f}, Equity: ${equity:.2f}")
                print(f"📊 Margin Level: {margin_level:.1f}%, Positions: {len(positions)}")
                print(f"📈 Today: {self.daily_trades} trades, ${self.daily_profit:.2f} profit")
            
        except Exception as e:
            error_msg = f"Trading cycle error: {e}"
            print(f"❌ {error_msg}")
            
            if self.telegram.enabled:
                self.telegram.send_error_alert("Trading Cycle", str(e))
    
    def start_trading(self, cycles=10, delay=60):
        """Start the AI-MT5 trading bot"""
        print(f"🚀 Starting AI-MT5 Trading Bot")
        print(f"🧠 AI Status: {'Enabled' if self.ai_predictor else 'Disabled'}")
        print(f"🏦 MT5 Status: {'Connected' if self.mt5_conn and self.mt5_conn.connected else 'Disconnected'}")
        print(f"📱 Telegram: {'Enabled' if self.telegram.enabled else 'Disabled'}")
        print(f"⏰ Running {cycles} cycles with {delay}s delay")
        
        self.is_trading = True
        
        try:
            for i in range(cycles):
                if not self.is_trading:
                    break
                
                print(f"\n📈 Cycle {i+1}/{cycles}")
                self.run_trading_cycle()
                
                if i < cycles - 1:
                    print(f"⏳ Waiting {delay} seconds until next cycle...")
                    time.sleep(delay)
                    
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
            self.stop_trading()
        except Exception as e:
            print(f"❌ Bot error: {e}")
            if self.telegram.enabled:
                self.telegram.send_error_alert("Bot Exception", str(e))
            self.stop_trading()
    
    def stop_trading(self):
        """Stop the trading bot"""
        self.is_trading = False
        
        # Send daily summary
        if self.telegram.enabled:
            positions = self.mt5_trader.get_position_info() if self.mt5_trader else []
            win_rate = 0.5  # Placeholder - calculate actual win rate
            self.telegram.send_daily_summary(
                self.daily_trades, 
                self.daily_profit, 
                win_rate, 
                len(positions)
            )
        
        # Disconnect MT5
        if self.mt5_conn:
            self.mt5_conn.disconnect()
        
        print("🏁 AI-MT5 Trading Bot stopped")

# Test function
def test_ai_mt5_bot():
    """Test the AI-MT5 trading bot"""
    print("🧪 Testing AI-MT5 Trading Bot...")
    
    # Initialize bot with demo account
    bot = AIMT5TradingBot(account_type="demo")
    
    # Run a short test
    if bot.mt5_conn and bot.mt5_conn.connected:
        bot.start_trading(cycles=3, delay=10)
    else:
        print("❌ Cannot run test - MT5 not connected")

if __name__ == "__main__":
    # For production, use auto account selection
    # bot = AIMT5TradingBot(account_type="auto")
    # bot.start_trading(cycles=100, delay=60)
    
    # For testing
    test_ai_mt5_bot()
