import pandas as pd
import numpy as np
import time
import json
import os
from datetime import datetime, timedelta
from binance.client import Client
import config  # This pulls keys from config.py
import warnings
warnings.filterwarnings('ignore')

# Import AI Predictor
try:
    from ai_predictor_lite import AITradingPredictor
    AI_AVAILABLE = True
    print("🧠 AI Predictor loaded successfully!")
except ImportError as e:
    AI_AVAILABLE = False
    print(f"⚠️ AI Predictor not available: {e}")

# Optional notification imports (install with: pip install plyer requests)
try:
    from plyer import notification
    NOTIFICATIONS_AVAILABLE = True
except ImportError:
    NOTIFICATIONS_AVAILABLE = False
    print("📱 Desktop notifications not available. Install with: pip install plyer")

try:
    import requests
    WEB_NOTIFICATIONS_AVAILABLE = True
except ImportError:
    WEB_NOTIFICATIONS_AVAILABLE = False

class SmartTradingBot:
    def __init__(self, api_key, api_secret, symbol='BTCUSDT', testnet=True):
        self.client = Client(api_key, api_secret, testnet=testnet)
        self.symbol = symbol
        self.balance_threshold = 10  # Minimum USDT balance
        self.profit_target = 0.02    # 2% profit target
        self.stop_loss = 0.01        # 1% stop loss
        self.trade_quantity = 0.001  # BTC quantity per trade
        self.position = None         # Track current position
        self.buy_price = None        # Track buy price for profit calculation
        
        # AI Predictor integration
        self.ai_enabled = AI_AVAILABLE
        self.ai_predictor = None
        self.ai_weight = 0.4  # Weight for AI predictions (0-1)
        
        if self.ai_enabled:
            try:
                self.ai_predictor = AITradingPredictor(api_key, api_secret, symbol)
                if self.ai_predictor.load_model():
                    print(f"🧠 AI Model loaded for {symbol}")
                else:
                    print(f"⚠️ No pre-trained AI model found. Training new model...")
                    # Could auto-train here if desired
            except Exception as e:
                print(f"⚠️ AI initialization failed: {e}")
                self.ai_enabled = False
        
        # Enhanced logging and data storage
        self.log_file = f"trading_log_{datetime.now().strftime('%Y%m%d')}.json"
        self.data_file = f"market_data_{datetime.now().strftime('%Y%m%d')}.json"
        self.trade_history = []
        self.price_history = []
        self.indicator_history = []
        
        # Load existing data
        self.load_historical_data()
        
        # Notification settings
        self.enable_desktop_notifications = NOTIFICATIONS_AVAILABLE
        self.enable_web_notifications = True
        self.webhook_url = None  # Set this for Slack/Discord notifications
    
    def load_historical_data(self):
        """Load existing trading and market data"""
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r') as f:
                    data = json.load(f)
                    self.trade_history = data.get('trades', [])
                    self.position = data.get('position', None)
                    self.buy_price = data.get('buy_price', None)
            
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                    self.price_history = data.get('prices', [])
                    self.indicator_history = data.get('indicators', [])
                    
        except Exception as e:
            print(f"⚠️ Could not load historical data: {e}")
    
    def save_data_to_file(self):
        """Save trading data and market data to files"""
        try:
            # Save trading log
            log_data = {
                'timestamp': datetime.now().isoformat(),
                'trades': self.trade_history[-100:],  # Keep last 100 trades
                'position': self.position,
                'buy_price': self.buy_price,
                'total_trades': len(self.trade_history)
            }
            
            with open(self.log_file, 'w') as f:
                json.dump(log_data, f, indent=2)
            
            # Save market data
            market_data = {
                'timestamp': datetime.now().isoformat(),
                'prices': self.price_history[-1000:],  # Keep last 1000 price points
                'indicators': self.indicator_history[-1000:]
            }
            
            with open(self.data_file, 'w') as f:
                json.dump(market_data, f, indent=2)
                
        except Exception as e:
            print(f"⚠️ Could not save data to file: {e}")
    
    def send_notification(self, title, message, trade_type=None):
        """Send notifications via multiple channels"""
        timestamp = datetime.now().strftime('%H:%M:%S')
        full_message = f"[{timestamp}] {message}"
        
        # Console notification (always show)
        if trade_type == 'BUY':
            print(f"🟢 {title}: {full_message}")
        elif trade_type == 'SELL':
            print(f"🔴 {title}: {full_message}")
        else:
            print(f"🔔 {title}: {full_message}")
        
        # Desktop notification
        if self.enable_desktop_notifications:
            try:
                notification.notify(
                    title=f"🤖 Trading Bot - {title}",
                    message=message,
                    timeout=10
                )
            except Exception as e:
                print(f"⚠️ Desktop notification failed: {e}")
        
        # Webhook notification (Slack/Discord)
        if self.webhook_url and WEB_NOTIFICATIONS_AVAILABLE:
            try:
                payload = {
                    "text": f"🤖 **{title}**\n{full_message}",
                    "username": "Trading Bot"
                }
                requests.post(self.webhook_url, json=payload, timeout=5)
            except Exception as e:
                print(f"⚠️ Webhook notification failed: {e}")
    
    def send_dashboard_update(self, current_price, indicators, balance, reason=None):
        """Send real-time data to dashboard server"""
        if not WEB_NOTIFICATIONS_AVAILABLE:
            return
            
        try:
            # Prepare price history (last 100 points)
            price_history = []
            for i, data in enumerate(self.price_history[-100:]):
                price_history.append({
                    'time': data['timestamp'],
                    'price': data['price']
                })
            
            # Prepare indicator history (last 100 points)  
            indicator_history = []
            for data in self.indicator_history[-100:]:
                try:
                    indicator_history.append({
                        'timestamp': data['timestamp'],
                        'rsi': data.get('rsi'),
                        'sma_10': data.get('sma_10'),
                        'sma_20': data.get('sma_20'),
                        'bb_upper': data.get('bb_upper'),
                        'bb_lower': data.get('bb_lower'),
                        'macd': data.get('macd')
                    })
                except (KeyError, TypeError):
                    # Skip malformed data
                    continue
            
            # Prepare trade log (last 50 entries)
            trade_log = []
            for trade in self.trade_history[-50:]:
                log_entry = f"[{trade['timestamp'][:19]}] {trade['type']} {trade['quantity']} {self.symbol} at ${trade['price']:.2f} - {trade['reason']}"
                if trade.get('profit_usd'):
                    log_entry += f" | Profit: ${trade['profit_usd']:.2f}"
                trade_log.append(log_entry)
            
            # Add current analysis if provided
            if reason:
                trade_log.append(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Market Analysis: {reason}")
            
            # Prepare dashboard data
            dashboard_data = {
                "price": current_price,
                "balance": balance,
                "tradeLog": trade_log,
                "indicators": {
                    "rsi": indicators.get('rsi', 50),
                    "sma_10": indicators.get('sma_10', current_price),
                    "sma_20": indicators.get('sma_20', current_price),
                    "bb_upper": indicators.get('bb_upper', current_price * 1.02),
                    "bb_lower": indicators.get('bb_lower', current_price * 0.98),
                    "macd": indicators.get('macd', 0)
                },
                "priceHistory": price_history,
                "indicatorHistory": indicator_history
            }
            
            # Send to dashboard server
            response = requests.post(
                'http://localhost:3001/update-data',
                json=dashboard_data,
                timeout=5
            )
            
            if response.status_code == 200:
                print("📡 Dashboard updated successfully")
            else:
                print(f"⚠️ Dashboard update failed: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            print("⚠️ Dashboard server not available")
        except Exception as e:
            print(f"⚠️ Dashboard update failed: {e}")
    
    def log_trade(self, trade_type, price, quantity, reason, profit=None):
        """Log trade details with comprehensive information"""
        trade_data = {
            'timestamp': datetime.now().isoformat(),
            'type': trade_type,
            'symbol': self.symbol,
            'price': price,
            'quantity': quantity,
            'reason': reason,
            'profit_usd': profit,
            'profit_pct': (profit / (price * quantity) * 100) if profit else None
        }
        
        self.trade_history.append(trade_data)
        
        # Send notification
        if trade_type == 'BUY':
            self.send_notification(
                "BUY ORDER EXECUTED", 
                f"Bought {quantity} BTC at ${price:.2f} - {reason}",
                'BUY'
            )
        elif trade_type == 'SELL':
            profit_text = f" | Profit: ${profit:.2f}" if profit else ""
            self.send_notification(
                "SELL ORDER EXECUTED", 
                f"Sold {quantity} BTC at ${price:.2f}{profit_text} - {reason}",
                'SELL'
            )
        
        # Save to file
        self.save_data_to_file()
    
    def store_market_data(self, price, indicators):
        """Store current market data for analysis and charting"""
        timestamp = datetime.now().isoformat()
        
        # Store price data
        price_data = {
            'timestamp': timestamp,
            'price': price,
            'symbol': self.symbol
        }
        self.price_history.append(price_data)
        
        # Store indicator data
        indicator_data = {
            'timestamp': timestamp,
            'rsi': indicators.get('rsi'),
            'sma_10': indicators.get('sma_10'),
            'sma_20': indicators.get('sma_20'),
            'bb_upper': indicators.get('bb_upper'),
            'bb_middle': indicators.get('bb_middle'),
            'bb_lower': indicators.get('bb_lower'),
            'volume': indicators.get('volume')
        }
        self.indicator_history.append(indicator_data)
        
        # Keep only recent data in memory (last 1000 points)
        if len(self.price_history) > 1000:
            self.price_history = self.price_history[-1000:]
        if len(self.indicator_history) > 1000:
            self.indicator_history = self.indicator_history[-1000:]
        
    def get_current_price(self):
        """Get current price for the trading pair"""
        try:
            ticker = self.client.get_symbol_ticker(symbol=self.symbol)
            return float(ticker['price'])
        except Exception as e:
            print(f"Error getting price: {e}")
            return None
    
    def get_historical_data(self, interval='1m', lookback='100'):
        """Get historical kline data for analysis"""
        try:
            klines = self.client.get_historical_klines(
                self.symbol, interval, f"{lookback} minutes ago UTC"
            )
            
            # Convert to DataFrame
            df = pd.DataFrame(klines, columns=[
                'timestamp', 'open', 'high', 'low', 'close', 'volume',
                'close_time', 'quote_asset_volume', 'number_of_trades',
                'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
            ])
            
            # Convert to numeric and datetime
            df['close'] = pd.to_numeric(df['close'])
            df['high'] = pd.to_numeric(df['high'])
            df['low'] = pd.to_numeric(df['low'])
            df['volume'] = pd.to_numeric(df['volume'])
            df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
            
            return df
        except Exception as e:
            print(f"Error getting historical data: {e}")
            return None
    
    def calculate_indicators(self, df):
        """Calculate technical indicators for trading decisions"""
        # Simple Moving Averages
        df['sma_10'] = df['close'].rolling(window=10).mean()
        df['sma_20'] = df['close'].rolling(window=20).mean()
        
        # RSI (Relative Strength Index)
        delta = df['close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=14).mean()
        rs = gain / loss
        df['rsi'] = 100 - (100 / (1 + rs))
        
        # Bollinger Bands
        df['bb_middle'] = df['close'].rolling(window=20).mean()
        bb_std = df['close'].rolling(window=20).std()
        df['bb_upper'] = df['bb_middle'] + (bb_std * 2)
        df['bb_lower'] = df['bb_middle'] - (bb_std * 2)
        
        # Additional indicators for enhanced analysis
        # MACD
        exp1 = df['close'].ewm(span=12, adjust=False).mean()
        exp2 = df['close'].ewm(span=26, adjust=False).mean()
        df['macd'] = exp1 - exp2
        df['macd_signal'] = df['macd'].ewm(span=9, adjust=False).mean()
        df['macd_histogram'] = df['macd'] - df['macd_signal']
        
        # Volume indicators
        df['volume_sma'] = df['volume'].rolling(window=20).mean()
        df['volume_ratio'] = df['volume'] / df['volume_sma']
        
        # Price change percentage
        df['price_change_pct'] = df['close'].pct_change() * 100
        
        return df
    
    def analyze_market_trend(self, df):
        """Enhanced market trend analysis with AI predictions"""
        if df is None or len(df) < 20:
            return "HOLD", "Insufficient data", None
        
        latest = df.iloc[-1]
        prev = df.iloc[-2]
        
        signals = []
        ai_prediction = None
        ai_confidence = 0.0
        
        # AI Prediction (if available)
        if self.ai_enabled and self.ai_predictor and self.ai_predictor.model is not None:
            try:
                # Prepare current market data for AI
                current_data = df.iloc[-1:].copy()  # Get latest data
                
                # Get AI prediction
                ai_action, ai_confidence = self.ai_predictor.predict(current_data)
                ai_prediction = {
                    'action': ai_action,
                    'confidence': ai_confidence
                }
                
                if ai_confidence > 0.6:  # High confidence threshold
                    if ai_action == 'BUY':
                        signals.append(f"🧠 AI-BUY (Confidence: {ai_confidence:.2f})")
                    elif ai_action == 'SELL':
                        signals.append(f"🧠 AI-SELL (Confidence: {ai_confidence:.2f})")
                    else:
                        signals.append(f"🧠 AI-HOLD (Confidence: {ai_confidence:.2f})")
                else:
                    signals.append(f"🧠 AI-UNCERTAIN (Confidence: {ai_confidence:.2f})")
                    
            except Exception as e:
                print(f"⚠️ AI prediction error: {e}")
        
        # Traditional Technical Analysis
        # Moving Average Crossover Strategy
        if latest['sma_10'] > latest['sma_20'] and prev['sma_10'] <= prev['sma_20']:
            signals.append("📈 BUY - MA Crossover")
        elif latest['sma_10'] < latest['sma_20'] and prev['sma_10'] >= prev['sma_20']:
            signals.append("📉 SELL - MA Crossover")
        
        # RSI Strategy
        if latest['rsi'] < 30:
            signals.append("📈 BUY - Oversold RSI")
        elif latest['rsi'] > 70:
            signals.append("📉 SELL - Overbought RSI")
        
        # Bollinger Bands Strategy
        if latest['close'] < latest['bb_lower']:
            signals.append("📈 BUY - Below Lower BB")
        elif latest['close'] > latest['bb_upper']:
            signals.append("📉 SELL - Above Upper BB")
        
        # Price momentum
        recent_change = df['close'].tail(5).pct_change().mean() * 100
        if recent_change > 0.5:
            signals.append("📈 BUY - Strong upward momentum")
        elif recent_change < -0.5:
            signals.append("📉 SELL - Strong downward momentum")
        
        # Enhanced Signal Decision with AI Integration
        buy_signals = [s for s in signals if "BUY" in s]
        sell_signals = [s for s in signals if "SELL" in s]
        
        # AI-weighted decision making
        final_decision = "HOLD"
        decision_reason = " | ".join(signals) if signals else "No clear signals"
        
        if ai_prediction and ai_confidence > 0.7:
            # High confidence AI prediction takes precedence
            if ai_prediction['action'] in ['BUY', 'SELL']:
                final_decision = ai_prediction['action']
                decision_reason = f"🧠 AI High Confidence: {ai_prediction['action']} ({ai_confidence:.2f}) | " + decision_reason
        else:
            # Traditional signal counting with AI as tiebreaker
            if len(buy_signals) > len(sell_signals):
                final_decision = "BUY"
            elif len(sell_signals) > len(buy_signals):
                final_decision = "SELL"
            elif ai_prediction and ai_confidence > 0.5:
                # Use AI as tiebreaker when traditional signals are mixed
                if ai_prediction['action'] in ['BUY', 'SELL']:
                    final_decision = ai_prediction['action']
                    decision_reason = f"🧠 AI Tiebreaker: {ai_prediction['action']} | " + decision_reason
        
        return final_decision, decision_reason, ai_prediction
    
    def get_account_balance(self):
        """Get account balance for USDT and BTC"""
        try:
            account = self.client.get_account()
            balances = {}
            for balance in account['balances']:
                if balance['asset'] in ['USDT', 'BTC']:
                    balances[balance['asset']] = {
                        'free': float(balance['free']),
                        'locked': float(balance['locked'])
                    }
            return balances
        except Exception as e:
            print(f"Error getting balance: {e}")
            return None
    
    def place_buy_order(self, current_price, reason="Manual order"):
        """Place a buy order"""
        try:
            # Check if we have enough USDT
            balances = self.get_account_balance()
            if balances and balances.get('USDT', {}).get('free', 0) >= (current_price * self.trade_quantity):
                
                order = self.client.create_test_order(
                    symbol=self.symbol,
                    side='BUY',
                    type='MARKET',
                    quantity=self.trade_quantity
                )
                
                self.position = 'LONG'
                self.buy_price = current_price
                
                # Log the trade
                self.log_trade('BUY', current_price, self.trade_quantity, reason)
                
                return True
            else:
                message = f"Insufficient USDT balance for buy order. Need: ${current_price * self.trade_quantity:.2f}"
                self.send_notification("ORDER FAILED", message)
                return False
                
        except Exception as e:
            error_msg = f"Error placing buy order: {e}"
            self.send_notification("ORDER ERROR", error_msg)
            return False
    
    def place_sell_order(self, current_price, reason="Manual order"):
        """Place a sell order"""
        try:
            # Check if we have BTC to sell
            balances = self.get_account_balance()
            if balances and balances.get('BTC', {}).get('free', 0) >= self.trade_quantity:
                
                order = self.client.create_test_order(
                    symbol=self.symbol,
                    side='SELL',
                    type='MARKET',
                    quantity=self.trade_quantity
                )
                
                # Calculate profit if we have a buy price
                profit_usd = None
                if self.buy_price:
                    profit_usd = (current_price - self.buy_price) * self.trade_quantity
                
                # Log the trade
                self.log_trade('SELL', current_price, self.trade_quantity, reason, profit_usd)
                
                self.position = None
                self.buy_price = None
                return True
            else:
                message = f"Insufficient BTC balance for sell order. Need: {self.trade_quantity} BTC"
                self.send_notification("ORDER FAILED", message)
                return False
                
        except Exception as e:
            error_msg = f"Error placing sell order: {e}"
            self.send_notification("ORDER ERROR", error_msg)
            return False
    
    def should_take_profit_or_stop_loss(self, current_price):
        """Check if we should take profit or cut losses"""
        if not self.position or not self.buy_price:
            return False, "No position"
        
        profit_pct = ((current_price - self.buy_price) / self.buy_price)
        
        if profit_pct >= self.profit_target:
            return True, f"Taking profit: {profit_pct*100:.2f}%"
        elif profit_pct <= -self.stop_loss:
            return True, f"Stop loss triggered: {profit_pct*100:.2f}%"
        
        return False, f"Holding position: {profit_pct*100:.2f}%"
    
    def run_trading_cycle(self):
        """Run one trading cycle with AI integration"""
        print(f"\n{'='*60}")
        print(f"🤖 Smart AI Trading Cycle - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{'='*60}")
        
        # Get current price
        current_price = self.get_current_price()
        if not current_price:
            return
        
        print(f"💎 Current {self.symbol} Price: ${current_price:.2f}")
        
        # Get historical data and analyze
        df = self.get_historical_data()
        df = self.calculate_indicators(df)
        signal, reason, ai_prediction = self.analyze_market_trend(df)
        
        # Store market data for logging and charts
        if df is not None and len(df) > 0:
            latest = df.iloc[-1]
            indicators = {
                'rsi': latest.get('rsi'),
                'sma_10': latest.get('sma_10'),
                'sma_20': latest.get('sma_20'),
                'bb_upper': latest.get('bb_upper'),
                'bb_middle': latest.get('bb_middle'),
                'bb_lower': latest.get('bb_lower'),
                'macd': latest.get('macd'),
                'volume': latest.get('volume'),
                # Add AI prediction to indicators
                'ai_prediction': ai_prediction['action'] if ai_prediction else 'N/A',
                'ai_confidence': ai_prediction['confidence'] if ai_prediction else 0.0
            }
            self.store_market_data(current_price, indicators)
        
        print(f"📊 Market Analysis: {signal}")
        print(f"📋 Reason: {reason}")
        
        # Display AI prediction info
        if ai_prediction:
            confidence_emoji = "🔥" if ai_prediction['confidence'] > 0.7 else "💪" if ai_prediction['confidence'] > 0.5 else "🤔"
            print(f"🧠 AI Prediction: {ai_prediction['action']} {confidence_emoji} (Confidence: {ai_prediction['confidence']:.2f})")
        else:
            print(f"🧠 AI Status: {'Enabled' if self.ai_enabled else 'Disabled'}")
        
        # Display technical indicators
        if df is not None and len(df) > 0:
            latest = df.iloc[-1]
            print(f"📈 Technical Indicators:")
            print(f"   RSI: {latest.get('rsi', 0):.1f}")
            print(f"   SMA 10: ${latest.get('sma_10', 0):.2f}")
            print(f"   SMA 20: ${latest.get('sma_20', 0):.2f}")
            print(f"   BB Upper: ${latest.get('bb_upper', 0):.2f}")
            print(f"   BB Lower: ${latest.get('bb_lower', 0):.2f}")
            print(f"   MACD: {latest.get('macd', 0):.4f}")
        
        # Check current position status
        if self.position:
            should_exit, exit_reason = self.should_take_profit_or_stop_loss(current_price)
            print(f"📈 Current Position: {self.position} at ${self.buy_price:.2f}")
            print(f"⚖️  Position Status: {exit_reason}")
            
            if should_exit:
                self.place_sell_order(current_price, exit_reason)
                return
        
        # Enhanced Trading logic with AI
        if signal == "BUY" and not self.position:
            confidence_msg = f" | AI Confidence: {ai_prediction['confidence']:.2f}" if ai_prediction else ""
            full_reason = reason + confidence_msg
            self.place_buy_order(current_price, full_reason)
        elif signal == "SELL" and self.position == "LONG":
            confidence_msg = f" | AI Confidence: {ai_prediction['confidence']:.2f}" if ai_prediction else ""
            full_reason = reason + confidence_msg
            self.place_sell_order(current_price, full_reason)
        else:
            print(f"⏸️  Action: HOLD - {reason}")
        
        # Display account balance
        balances = self.get_account_balance()
        if balances:
            print(f"💰 Balance: USDT: {balances.get('USDT', {}).get('free', 0):.2f}, BTC: {balances.get('BTC', {}).get('free', 0):.6f}")
        
        # Send dashboard update with current data including AI info
        if df is not None and len(df) > 0 and balances:
            latest = df.iloc[-1]
            indicators = {
                'rsi': latest.get('rsi', 50),
                'sma_10': latest.get('sma_10', current_price),
                'sma_20': latest.get('sma_20', current_price),
                'bb_upper': latest.get('bb_upper', current_price * 1.02),
                'bb_middle': latest.get('bb_middle', current_price),
                'bb_lower': latest.get('bb_lower', current_price * 0.98),
                'macd': latest.get('macd', 0),
                'volume': latest.get('volume', 0),
                # Include AI prediction data
                'ai_prediction': ai_prediction['action'] if ai_prediction else 'N/A',
                'ai_confidence': ai_prediction['confidence'] if ai_prediction else 0.0,
                'ai_enabled': self.ai_enabled
            }
            
            balance_data = {
                'USDT': float(balances.get('USDT', {}).get('free', 0)),
                'BTC': float(balances.get('BTC', {}).get('free', 0))
            }
            
            self.send_dashboard_update(current_price, indicators, balance_data, reason)
        
        # Save data after each cycle
        self.save_data_to_file()
    def start_trading(self, cycles=10, delay=60):
        """Start the AI-powered trading bot"""
        print(f"� Starting Smart AI Trading Bot for {self.symbol}")
        print(f"🧠 AI Status: {'Enabled' if self.ai_enabled else 'Disabled'}")
        print(f"⏰ Running {cycles} cycles with {delay}s delay between cycles")
        print(f"📊 Strategy: AI + Technical Analysis")
        
        try:
            for i in range(cycles):
                print(f"\n📈 Cycle {i+1}/{cycles}")
                self.run_trading_cycle()
                
                if i < cycles - 1:  # Don't sleep after last cycle
                    print(f"⏳ Waiting {delay} seconds until next cycle...")
                    time.sleep(delay)
                    
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
        except Exception as e:
            print(f"❌ Bot error: {e}")

# Initialize and run the bot
if __name__ == "__main__":
    # Use keys from config.py
    api_key = config.TESTNET_API_KEY
    api_secret = config.TESTNET_API_SECRET
    
    # Create bot instance
    bot = SmartTradingBot(api_key, api_secret, symbol='BTCUSDT', testnet=True)
    
    # Start trading (run 10 cycles with 60 seconds between each)
    bot.start_trading(cycles=10, delay=60)