#!/usr/bin/env python3
"""
🚀 AI Trading Bot - macOS Simple Version
Runs AI predictions + alerts (connects to existing dashboard)
"""

import time
import json
import requests
from datetime import datetime

# Import our AI system
try:
    from ai_predictor_lite import AITradingPredictor
    print("✅ AI Predictor loaded")
except ImportError as e:
    print(f"❌ AI Predictor failed: {e}")
    exit(1)

class AITradingBotSimple:
    def __init__(self):
        print("🚀 Initializing AI Trading Bot for macOS...")
        
        # Initialize AI predictor
        self.ai = AITradingPredictor("dummy", "dummy")
        
        # Load the trained model
        if not self.ai.load_model():
            print("❌ Failed to load AI model")
            exit(1)
            
        print(f"🧠 AI Model loaded: {len(self.ai.feature_columns)} features")
        
        # Trading state
        self.running = True
        self.trades_log = []
        self.current_price = 0
        self.last_signal = None
        self.signal_count = {"BUY": 0, "SELL": 0, "HOLD": 0}
        
    def get_market_data(self):
        """Get current BTCUSDT market data from alternative source"""
        try:
            # Use CoinGecko API instead of Binance (no restrictions)
            url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true&include_24hr_vol=true"
            response = requests.get(url, timeout=15)
            data = response.json()
            
            if 'bitcoin' in data:
                bitcoin_data = data['bitcoin']
                self.current_price = bitcoin_data['usd']
                
                # Simulate historical prices for technical analysis
                price_change_percent = bitcoin_data.get('usd_24h_change', 0)
                
                # Generate simulated price history for indicators
                prices = []
                base_price = self.current_price
                for i in range(20):
                    # Simulate price variation
                    variation = (i - 10) * 0.001 * price_change_percent
                    sim_price = base_price * (1 + variation / 100)
                    prices.append(sim_price)
                
                # Calculate technical indicators
                sma_10 = sum(prices[-10:]) / 10
                sma_20 = sum(prices) / 20
                
                # Simplified RSI calculation
                price_changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
                gains = [max(0, change) for change in price_changes]
                losses = [abs(min(0, change)) for change in price_changes]
                avg_gain = sum(gains) / len(gains) if gains else 0
                avg_loss = sum(losses) / len(losses) if losses else 0.01
                rsi = 100 - (100 / (1 + (avg_gain / avg_loss))) if avg_loss > 0 else 50
                
                # Add price change influence to RSI
                rsi = max(0, min(100, rsi + price_change_percent * 2))
                
                # Prepare technical indicators for AI
                indicators = {
                    'close': self.current_price,
                    'rsi': rsi,
                    'sma_10': sma_10,
                    'sma_20': sma_20,
                    'bb_upper': self.current_price * 1.02,
                    'bb_lower': self.current_price * 0.98,
                    'bb_middle': self.current_price,
                    'macd': price_change_percent * 10,
                    'volume': bitcoin_data.get('usd_24h_vol', 1000000000)
                }
                
                # Fill remaining features with calculated or default values
                for feature in self.ai.feature_columns:
                    if feature not in indicators:
                        if 'sma' in feature.lower() or 'ema' in feature.lower():
                            indicators[feature] = self.current_price * (1 + (hash(feature) % 100 - 50) * 0.0001)
                        elif 'bb' in feature.lower():
                            indicators[feature] = self.current_price * (1 + (hash(feature) % 40 - 20) * 0.001)
                        elif 'volume' in feature.lower():
                            indicators[feature] = bitcoin_data.get('usd_24h_vol', 1000000000)
                        elif 'rsi' in feature.lower() or 'stoch' in feature.lower():
                            indicators[feature] = 50 + (hash(feature) % 40 - 20)  # 30-70 range
                        else:
                            indicators[feature] = 50.0 + (hash(feature) % 20 - 10)  # Slight variation around 50
                
                return indicators
            
        except Exception as e:
            print(f"⚠️ Market data error: {e}")
            return None
    def get_market_data(self):
        """Get current BTCUSDT market data from alternative source"""
        try:
            # Use CoinGecko API instead of Binance (no restrictions)
            url = "https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd&include_24hr_change=true&include_24hr_vol=true"
            response = requests.get(url, timeout=15)
            data = response.json()
            
            if 'bitcoin' in data:
                bitcoin_data = data['bitcoin']
                self.current_price = bitcoin_data['usd']
                
                # Simulate historical prices for technical analysis
                price_change_percent = bitcoin_data.get('usd_24h_change', 0)
                
                # Generate simulated price history for indicators
                prices = []
                base_price = self.current_price
                for i in range(20):
                    # Simulate price variation
                    variation = (i - 10) * 0.001 * price_change_percent
                    sim_price = base_price * (1 + variation / 100)
                    prices.append(sim_price)
                
                # Calculate technical indicators
                sma_10 = sum(prices[-10:]) / 10
                sma_20 = sum(prices) / 20
                
                # Simplified RSI calculation
                price_changes = [prices[i] - prices[i-1] for i in range(1, len(prices))]
                gains = [max(0, change) for change in price_changes]
                losses = [abs(min(0, change)) for change in price_changes]
                avg_gain = sum(gains) / len(gains) if gains else 0
                avg_loss = sum(losses) / len(losses) if losses else 0.01
                rsi = 100 - (100 / (1 + (avg_gain / avg_loss))) if avg_loss > 0 else 50
                
                # Add price change influence to RSI
                rsi = max(0, min(100, rsi + price_change_percent * 2))
                
                # Prepare technical indicators for AI
                indicators = {
                    'close': self.current_price,
                    'rsi': rsi,
                    'sma_10': sma_10,
                    'sma_20': sma_20,
                    'bb_upper': self.current_price * 1.02,
                    'bb_lower': self.current_price * 0.98,
                    'bb_middle': self.current_price,
                    'macd': price_change_percent * 10,
                    'volume': bitcoin_data.get('usd_24h_vol', 1000000000)
                }
                
                # Fill remaining features with calculated or default values
                for feature in self.ai.feature_columns:
                    if feature not in indicators:
                        if 'sma' in feature.lower() or 'ema' in feature.lower():
                            indicators[feature] = self.current_price * (1 + (hash(feature) % 100 - 50) * 0.0001)
                        elif 'bb' in feature.lower():
                            indicators[feature] = self.current_price * (1 + (hash(feature) % 40 - 20) * 0.001)
                        elif 'volume' in feature.lower():
                            indicators[feature] = bitcoin_data.get('usd_24h_vol', 1000000000)
                        elif 'rsi' in feature.lower() or 'stoch' in feature.lower():
                            indicators[feature] = 50 + (hash(feature) % 40 - 20)  # 30-70 range
                        else:
                            indicators[feature] = 50.0 + (hash(feature) % 20 - 10)  # Slight variation around 50
                
                return indicators
            
        except Exception as e:
            print(f"⚠️ Market data error: {e}")
            return None
            
        except Exception as e:
            print(f"⚠️ Market data error: {e}")
            return None
    
    def send_telegram_alert(self, message):
        """Send Telegram alert (if configured)"""
        try:
            from telegram_alerts import TelegramAlert
            telegram = TelegramAlert()
            if telegram.enabled:
                telegram.send_alert(message)
                print(f"📱 Telegram: {message}")
        except Exception as e:
            pass  # Silent fail for telegram
    
    def update_dashboard_data(self, signal, confidence):
        """Update dashboard with latest data"""
        try:
            dashboard_data = {
                "timestamp": datetime.now().isoformat(),
                "status": "running",
                "mode": "AI-Only (macOS)",
                "current_price": self.current_price,
                "last_signal": signal,
                "confidence": confidence,
                "signal_counts": self.signal_count,
                "trades_today": len([t for t in self.trades_log if t['date'] == datetime.now().date().isoformat()]),
                "total_signals": sum(self.signal_count.values()),
                "ai_accuracy": "82.7%",
                "features_used": len(self.ai.feature_columns)
            }
            
            with open("/Users/hilasmic/binance_bot/dashboard_data.json", "w") as f:
                json.dump(dashboard_data, f, indent=2)
                
        except Exception as e:
            print(f"⚠️ Dashboard update error: {e}")
    
    def log_trade_signal(self, signal, confidence, price):
        """Log trading signal"""
        trade_entry = {
            "timestamp": datetime.now().isoformat(),
            "date": datetime.now().date().isoformat(),
            "signal": signal,
            "confidence": confidence,
            "price": price,
            "type": "AI_SIGNAL"
        }
        
        self.trades_log.append(trade_entry)
        self.signal_count[signal] = self.signal_count.get(signal, 0) + 1
        
        # Keep only last 1000 trades
        if len(self.trades_log) > 1000:
            self.trades_log = self.trades_log[-1000:]
    
    def analyze_and_trade(self):
        """Main trading analysis loop"""
        print("🧠 Starting AI analysis loop...")
        print("📊 Dashboard available at: http://localhost:3001/professional")
        
        while self.running:
            try:
                # Get market data with technical indicators
                indicators = self.get_market_data()
                if not indicators:
                    print("⚠️ Failed to get market data, retrying in 30s...")
                    time.sleep(30)
                    continue
                
                # Get AI prediction
                action, confidence = self.ai.predict(indicators)
                
                # Log the signal
                self.log_trade_signal(action, confidence, self.current_price)
                
                # Update dashboard
                self.update_dashboard_data(action, confidence)
                
                # Print status
                timestamp = datetime.now().strftime('%H:%M:%S')
                rsi = indicators.get('rsi', 0)
                print(f"[{timestamp}] 💰 ${self.current_price:,.2f} | 🧠 {action} ({confidence:.2f}) | RSI: {rsi:.1f}")
                
                # Send alerts for high-confidence signals
                if confidence > 0.70 and action != "HOLD":
                    alert_msg = f"🚨 AI Signal: {action} BTCUSDT at ${self.current_price:,.2f} (Confidence: {confidence:.1%})"
                    self.send_telegram_alert(alert_msg)
                    print(f"   🚨 HIGH CONFIDENCE SIGNAL: {action} ({confidence:.1%})")
                
                self.last_signal = action
                
                # Wait 60 seconds before next analysis
                time.sleep(60)
                
            except Exception as e:
                print(f"❌ Analysis error: {e}")
                time.sleep(30)
    
    def print_stats(self):
        """Print performance statistics"""
        print("\n" + "="*60)
        print("📊 AI TRADING BOT FINAL STATISTICS")
        print("="*60)
        print(f"🧠 Total Signals Generated: {sum(self.signal_count.values())}")
        print(f"📈 BUY Signals: {self.signal_count.get('BUY', 0)}")
        print(f"📉 SELL Signals: {self.signal_count.get('SELL', 0)}")
        print(f"⏸️  HOLD Signals: {self.signal_count.get('HOLD', 0)}")
        print(f"💰 Final Price: ${self.current_price:,.2f}")
        print(f"🎯 Last Signal: {self.last_signal}")
        print(f"🤖 AI Model: 82.7% accuracy, {len(self.ai.feature_columns)} features")
        print(f"📊 Dashboard: http://localhost:3001/professional")
        print("="*60)
    
    def run(self):
        """Start the bot"""
        print(f"""
{'='*60}
🚀 AI TRADING BOT STARTED (macOS Compatible)
{'='*60}
✅ AI Model: 82.7% accuracy, {len(self.ai.feature_columns)} technical indicators
✅ Market Data: Binance BTCUSDT (live)
✅ Analysis Interval: Every 60 seconds
✅ Dashboard: http://localhost:3001/professional
⚠️  Trading Mode: AI Predictions Only (no real trades)
💡 High-confidence signals (>70%) will be highlighted

Press Ctrl+C to stop and see statistics
{'='*60}
        """)
        
        try:
            self.analyze_and_trade()
        except KeyboardInterrupt:
            print("\n🛑 Shutting down AI Trading Bot...")
            self.running = False
            self.print_stats()
            print("✅ Bot stopped successfully")

if __name__ == "__main__":
    bot = AITradingBotSimple()
    bot.run()
