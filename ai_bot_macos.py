#!/usr/bin/env python3
"""
🚀 AI Trading Bot - macOS Compatible Version
Runs AI predictions + Dashboard + Alerts (no MT5 direct trading)
"""

import time
import json
import asyncio
import threading
import subprocess
from datetime import datetime

# Import our AI system
try:
    from ai_predictor_lite import AITradingPredictor
    print("✅ AI Predictor loaded")
except ImportError as e:
    print(f"❌ AI Predictor failed: {e}")
    exit(1)

# Import Binance for market data
try:
    import requests
    print("✅ Market data module ready")
except ImportError:
    print("❌ Install requests: pip install requests")
    exit(1)

class AITradingBotMacOS:
    def __init__(self):
        print("🚀 Initializing AI Trading Bot for macOS...")
        
        # Initialize AI predictor with dummy keys (we'll use public data)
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
        
        # Start dashboard server
        self.start_dashboard_server()
        
    def start_dashboard_server(self):
        """Start the professional dashboard server"""
        print("🌐 Starting dashboard server...")
        try:
            # Start Node.js server in background
            subprocess.Popen([
                "node", "-e", """
                const express = require('express');
                const http = require('http');
                const socketIo = require('socket.io');
                const path = require('path');
                const fs = require('fs');
                
                const app = express();
                const server = http.createServer(app);
                const io = socketIo(server);
                
                app.use(express.static('.'));
                
                app.get('/professional', (req, res) => {
                    res.sendFile(path.resolve('professional.html'));
                });
                
                // API endpoints for dashboard
                app.get('/api/status', (req, res) => {
                    try {
                        const data = fs.readFileSync('dashboard_data.json', 'utf8');
                        res.json(JSON.parse(data));
                    } catch (e) {
                        res.json({
                            status: 'running',
                            mode: 'AI-Only',
                            current_price: 0,
                            last_signal: 'HOLD',
                            confidence: 0,
                            trades_today: 0
                        });
                    }
                });
                
                io.on('connection', (socket) => {
                    console.log('📊 Dashboard connected');
                });
                
                server.listen(3001, () => {
                    console.log('🌐 Dashboard server running on http://localhost:3001/professional');
                });
                """
            ], cwd="/Users/hilasmic/binance_bot")
            time.sleep(2)
            print("✅ Dashboard server started on http://localhost:3001/professional")
        except Exception as e:
            print(f"⚠️ Dashboard server failed: {e}")
    
    def get_market_data(self):
        """Get current BTCUSDT market data from Binance"""
        try:
            url = "https://api.binance.com/api/v3/ticker/24hr?symbol=BTCUSDT"
            response = requests.get(url, timeout=10)
            data = response.json()
            
            # Get klines for technical analysis
            klines_url = "https://api.binance.com/api/v3/klines?symbol=BTCUSDT&interval=1m&limit=100"
            klines_response = requests.get(klines_url, timeout=10)
            klines_data = klines_response.json()
            
            if klines_data and len(klines_data) > 0:
                latest_candle = klines_data[-1]
                self.current_price = float(latest_candle[4])  # Close price
                
                # Prepare data for AI
                market_data = {
                    'close': self.current_price,
                    'volume': float(data['volume']),
                    'price_change_percent': float(data['priceChangePercent']),
                }
                
                return market_data
            
        except Exception as e:
            print(f"⚠️ Market data error: {e}")
            return None
    
    def calculate_technical_indicators(self, market_data):
        """Calculate basic technical indicators for AI"""
        try:
            # For demo, use simple moving averages
            price = market_data['close']
            
            # Simulate technical indicators (in real scenario, we'd calculate from historical data)
            indicators = {
                'close': price,
                'rsi': 50 + (market_data.get('price_change_percent', 0) * 2),  # Simulated RSI
                'sma_10': price * 1.002,  # Simulated SMA
                'sma_20': price * 1.001,
                'bb_upper': price * 1.02,
                'bb_lower': price * 0.98,
                'bb_middle': price,
                'macd': market_data.get('price_change_percent', 0) * 10,
                'volume': market_data['volume']
            }
            
            # Add more indicators to match AI model
            for i in range(len(self.ai.feature_columns)):
                feature = self.ai.feature_columns[i]
                if feature not in indicators:
                    indicators[feature] = 50.0  # Default neutral value
            
            return indicators
            
        except Exception as e:
            print(f"⚠️ Technical indicators error: {e}")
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
            print(f"⚠️ Telegram error: {e}")
    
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
                "total_signals": sum(self.signal_count.values())
            }
            
            with open("/Users/hilasmic/binance_bot/dashboard_data.json", "w") as f:
                json.dump(dashboard_data, f)
                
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
        
        while self.running:
            try:
                # Get market data
                market_data = self.get_market_data()
                if not market_data:
                    time.sleep(30)
                    continue
                
                # Calculate technical indicators
                indicators = self.calculate_technical_indicators(market_data)
                if not indicators:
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
                print(f"[{timestamp}] 🧠 AI: {action} ({confidence:.2f}) | Price: ${self.current_price:,.2f}")
                
                # Send alerts for high-confidence signals
                if confidence > 0.70 and action != "HOLD":
                    alert_msg = f"🚨 AI Signal: {action} BTCUSDT at ${self.current_price:,.2f} (Confidence: {confidence:.1%})"
                    self.send_telegram_alert(alert_msg)
                
                self.last_signal = action
                
                # Wait 60 seconds before next analysis
                time.sleep(60)
                
            except Exception as e:
                print(f"❌ Analysis error: {e}")
                time.sleep(30)
    
    def print_stats(self):
        """Print performance statistics"""
        print("\n📊 AI Trading Bot Statistics:")
        print(f"   🧠 Total Signals: {sum(self.signal_count.values())}")
        print(f"   📈 BUY Signals: {self.signal_count['BUY']}")
        print(f"   📉 SELL Signals: {self.signal_count['SELL']}")
        print(f"   ⏸️  HOLD Signals: {self.signal_count['HOLD']}")
        print(f"   💰 Current Price: ${self.current_price:,.2f}")
        print(f"   🎯 Last Signal: {self.last_signal}")
        print(f"   🌐 Dashboard: http://localhost:3001/professional")
    
    def run(self):
        """Start the bot"""
        print("""
🚀 AI TRADING BOT STARTED (macOS Compatible)
=====================================
✅ AI Model: 82.7% accuracy, 29 indicators
✅ Market Data: Binance BTCUSDT
✅ Dashboard: http://localhost:3001/professional
⚠️  Mode: AI Predictions Only (no real trading)

Press Ctrl+C to stop
        """)
        
        try:
            self.analyze_and_trade()
        except KeyboardInterrupt:
            print("\n🛑 Shutting down bot...")
            self.running = False
            self.print_stats()
            print("✅ Bot stopped successfully")

if __name__ == "__main__":
    bot = AITradingBotMacOS()
    bot.run()
