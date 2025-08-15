#!/usr/bin/env python3
"""
Demo Trading Bot with Telegram Integration
Simulates trading activity and sends real Telegram alerts
"""

import time
import random
import json
from datetime import datetime, timedelta
from config_mt5 import TELEGRAM_CONFIG
from telegram_alerts import TelegramAlert

class DemoTradingBot:
    def __init__(self):
        """Initialize demo trading bot with Telegram alerts"""
        self.telegram = TelegramAlert()
        self.is_running = False
        self.balance = 10000.0  # Demo balance
        self.positions = []
        self.trade_count = 0
        self.daily_profit = 0.0
        
        # Trading pairs
        self.symbols = ["BTCUSD", "EURUSD", "XAUUSD", "GBPUSD"]
        
        print("🤖 Demo Trading Bot Initialized")
        print(f"📱 Telegram Alerts: {'Enabled' if self.telegram.enabled else 'Disabled'}")
        
        # Send startup notification
        if self.telegram.enabled:
            self.telegram.send_startup_alert("Demo v1.0", "Enabled", "Demo Account")
    
    def generate_market_data(self, symbol):
        """Generate realistic market data for a symbol"""
        base_prices = {
            "BTCUSD": 95000,
            "EURUSD": 1.085,
            "XAUUSD": 2650,
            "GBPUSD": 1.275
        }
        
        base_price = base_prices.get(symbol, 100)
        # Add random variation (-2% to +2%)
        variation = random.uniform(-0.02, 0.02)
        current_price = base_price * (1 + variation)
        
        return {
            "price": current_price,
            "change": variation * 100,
            "volume": random.randint(10000, 1000000)
        }
    
    def analyze_signal(self, symbol, price_data):
        """Generate AI trading signal"""
        # Simulate AI analysis
        confidence = random.uniform(0.3, 0.95)
        
        if confidence > 0.7:
            action = random.choice(["BUY", "SELL"])
            prediction = "BULLISH" if action == "BUY" else "BEARISH"
        else:
            action = "HOLD"
            prediction = "NEUTRAL"
        
        return {
            "action": action,
            "confidence": confidence,
            "prediction": prediction
        }
    
    def execute_trade(self, symbol, action, price, confidence):
        """Simulate trade execution"""
        if action == "HOLD":
            return None
        
        lot_size = 0.01
        sl_distance = price * 0.01  # 1% stop loss
        tp_distance = price * 0.02  # 2% take profit
        
        if action == "BUY":
            stop_loss = price - sl_distance
            take_profit = price + tp_distance
        else:  # SELL
            stop_loss = price + sl_distance
            take_profit = price - tp_distance
        
        # Simulate execution success (90% success rate)
        success = random.random() > 0.1
        
        if success:
            trade_id = f"T{self.trade_count + 1:04d}"
            self.trade_count += 1
            
            # Calculate potential profit/loss
            profit_potential = random.uniform(-50, 150)  # -$50 to +$150
            self.daily_profit += profit_potential
            
            trade_info = {
                "trade_id": trade_id,
                "symbol": symbol,
                "action": action,
                "price": price,
                "lot_size": lot_size,
                "stop_loss": stop_loss,
                "take_profit": take_profit,
                "timestamp": datetime.now(),
                "profit": profit_potential
            }
            
            self.positions.append(trade_info)
            
            # Send Telegram alert
            if self.telegram.enabled:
                self.telegram.send_trade_alert(
                    action=action,
                    symbol=symbol,
                    price=price,
                    confidence=confidence,
                    ai_prediction=trade_info.get("prediction", "N/A"),
                    lot_size=lot_size,
                    sl=stop_loss,
                    tp=take_profit,
                    result="EXECUTED"
                )
            
            print(f"✅ {action} {symbol} at ${price:.4f} (Confidence: {confidence:.1%})")
            return trade_info
        else:
            # Send error alert
            if self.telegram.enabled:
                self.telegram.send_error_alert(
                    "Trade Execution",
                    f"Failed to execute {action} order for {symbol}",
                    f"Price: ${price:.4f}, Market conditions unfavorable"
                )
            
            print(f"❌ Failed to execute {action} {symbol}")
            return None
    
    def close_random_position(self):
        """Randomly close an open position"""
        if not self.positions:
            return
        
        position = random.choice(self.positions)
        self.positions.remove(position)
        
        # Calculate final profit
        final_profit = random.uniform(-100, 200)
        self.daily_profit += final_profit - position.get("profit", 0)
        
        print(f"🔒 Closed {position['action']} {position['symbol']} - Profit: ${final_profit:.2f}")
    
    def send_account_update(self):
        """Send account status update"""
        if not self.telegram.enabled:
            return
        
        equity = self.balance + self.daily_profit
        margin_level = random.uniform(200, 800)  # Healthy margin
        
        self.telegram.send_account_alert(
            balance=self.balance,
            equity=equity,
            margin_level=margin_level,
            positions_count=len(self.positions)
        )
    
    def send_daily_summary(self):
        """Send daily trading summary"""
        if not self.telegram.enabled:
            return
        
        win_rate = random.uniform(0.6, 0.8)  # 60-80% win rate
        
        self.telegram.send_daily_summary(
            trades_today=self.trade_count,
            total_profit=self.daily_profit,
            win_rate=win_rate,
            current_positions=len(self.positions)
        )
    
    def run_trading_cycle(self):
        """Run one trading cycle"""
        print(f"\n📊 Trading Cycle - {datetime.now().strftime('%H:%M:%S')}")
        
        # Analyze each symbol
        for symbol in self.symbols:
            price_data = self.generate_market_data(symbol)
            signal = self.analyze_signal(symbol, price_data)
            
            print(f"   {symbol}: ${price_data['price']:.4f} - {signal['action']} ({signal['confidence']:.1%})")
            
            # Execute trade if signal is strong enough
            if signal['confidence'] > 0.75:
                self.execute_trade(
                    symbol=symbol,
                    action=signal['action'],
                    price=price_data['price'],
                    confidence=signal['confidence']
                )
        
        # Randomly close some positions
        if len(self.positions) > 2 and random.random() > 0.7:
            self.close_random_position()
        
        # Send account update every 5 cycles
        if self.trade_count % 5 == 0:
            self.send_account_update()
        
        print(f"   💰 Daily P&L: ${self.daily_profit:.2f} | Open Positions: {len(self.positions)}")
    
    def start_trading(self, cycles=50, delay=30):
        """Start the demo trading bot"""
        print(f"\n🚀 Starting Demo Trading Bot")
        print(f"   Cycles: {cycles} | Delay: {delay}s")
        print(f"   Telegram Alerts: {'✅ Enabled' if self.telegram.enabled else '❌ Disabled'}")
        print("   Press Ctrl+C to stop")
        print("=" * 60)
        
        self.is_running = True
        cycle_count = 0
        
        try:
            while self.is_running and cycle_count < cycles:
                self.run_trading_cycle()
                cycle_count += 1
                
                # Send daily summary every 20 cycles
                if cycle_count % 20 == 0:
                    self.send_daily_summary()
                
                time.sleep(delay)
                
        except KeyboardInterrupt:
            print("\n🛑 Bot stopped by user")
        except Exception as e:
            print(f"\n❌ Error: {e}")
            if self.telegram.enabled:
                self.telegram.send_error_alert("Bot Error", str(e))
        finally:
            self.stop_trading()
    
    def stop_trading(self):
        """Stop the trading bot"""
        self.is_running = False
        self.send_daily_summary()
        print("🏁 Demo Trading Bot stopped")

def main():
    """Main function"""
    print("🤖 DEMO AI TRADING BOT WITH TELEGRAM ALERTS")
    print("=" * 60)
    
    # Create and start bot
    bot = DemoTradingBot()
    
    # Run for 30 minutes with 30-second intervals
    bot.start_trading(cycles=60, delay=30)

if __name__ == "__main__":
    main()
