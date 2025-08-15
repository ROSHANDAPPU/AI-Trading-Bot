#!/usr/bin/env python3
"""
💰 Auto Lot Rebalancing System
Dynamically adjusts position sizes based on account growth and performance
"""

import json
import math
from datetime import datetime, timedelta
from typing import Dict, List, Tuple

class AutoLotRebalancer:
    def __init__(self, initial_balance: float = 5000):
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.performance_history = []
        self.rebalance_frequency = 7  # Days between rebalancing
        self.last_rebalance = datetime.now() - timedelta(days=7)
        
        # Rebalancing parameters
        self.base_risk_percent = 1.0  # Base risk per trade
        self.max_risk_percent = 3.0   # Maximum risk per trade
        self.min_risk_percent = 0.25  # Minimum risk per trade
        self.performance_multiplier = 1.5  # How much performance affects lot size
        
    def calculate_dynamic_lot_size(self, symbol: str, current_price: float, 
                                 stop_loss_points: int, win_rate: float = 0.7) -> float:
        """
        Calculate optimal lot size based on:
        - Current account balance
        - Recent performance
        - Win rate
        - Volatility
        """
        
        # Base calculation using Kelly Criterion
        if win_rate > 0.5:
            kelly_fraction = (win_rate * 2 - 1) / 1  # Simplified Kelly
            kelly_fraction = min(kelly_fraction, 0.25)  # Cap at 25%
        else:
            kelly_fraction = self.min_risk_percent / 100
        
        # Adjust based on account growth
        growth_factor = self.current_balance / self.initial_balance
        
        if growth_factor > 1.5:  # Account grew 50%+
            risk_multiplier = 1.2
        elif growth_factor > 1.2:  # Account grew 20%+
            risk_multiplier = 1.1
        elif growth_factor < 0.8:  # Account down 20%+
            risk_multiplier = 0.7
        elif growth_factor < 0.9:  # Account down 10%+
            risk_multiplier = 0.85
        else:
            risk_multiplier = 1.0
        
        # Calculate recent performance factor
        performance_factor = self.get_recent_performance_factor()
        
        # Final risk percentage
        risk_percent = self.base_risk_percent * risk_multiplier * performance_factor * kelly_fraction * 10
        risk_percent = max(self.min_risk_percent, min(self.max_risk_percent, risk_percent))
        
        # Calculate lot size
        risk_amount = self.current_balance * (risk_percent / 100)
        
        # Determine point value based on symbol
        point_values = {
            'BTCUSD': 1.0,
            'EURUSD': 100000,  # 1 lot = 100,000 EUR
            'XAUUSD': 100,     # 1 lot = 100 oz
            'GBPUSD': 100000,
            'USDJPY': 100000
        }
        
        point_value = point_values.get(symbol, 1.0)
        pip_value = point_value * 0.0001 if 'JPY' not in symbol else point_value * 0.01
        
        if symbol == 'BTCUSD':
            # For Bitcoin, calculate based on dollar amount
            lot_size = risk_amount / (stop_loss_points * 1.0)  # $1 per point
        else:
            # For forex and commodities
            lot_size = risk_amount / (stop_loss_points * pip_value)
        
        # Round to acceptable lot sizes
        if lot_size >= 1.0:
            lot_size = round(lot_size, 1)
        elif lot_size >= 0.1:
            lot_size = round(lot_size, 2)
        else:
            lot_size = round(lot_size, 3)
        
        # Ensure minimum lot size
        min_lot = 0.01
        max_lot = min(10.0, self.current_balance / 1000)  # Max based on balance
        
        lot_size = max(min_lot, min(max_lot, lot_size))
        
        return lot_size
    
    def get_recent_performance_factor(self) -> float:
        """Calculate performance factor based on recent trades"""
        if len(self.performance_history) < 5:
            return 1.0
        
        recent_trades = self.performance_history[-10:]  # Last 10 trades
        wins = sum(1 for trade in recent_trades if trade['profit'] > 0)
        total_profit = sum(trade['profit'] for trade in recent_trades)
        
        win_rate = wins / len(recent_trades)
        avg_profit = total_profit / len(recent_trades)
        
        # Performance factor between 0.5 and 1.5
        performance_factor = 0.5 + (win_rate * 0.5) + (min(avg_profit / 100, 0.5))
        
        return max(0.5, min(1.5, performance_factor))
    
    def update_balance(self, new_balance: float):
        """Update current balance"""
        self.current_balance = new_balance
    
    def record_trade(self, symbol: str, lot_size: float, entry_price: float, 
                    exit_price: float, trade_type: str):
        """Record a completed trade for performance tracking"""
        if trade_type.upper() == 'BUY':
            profit = (exit_price - entry_price) * lot_size
        else:  # SELL
            profit = (entry_price - exit_price) * lot_size
        
        trade_record = {
            'timestamp': datetime.now().isoformat(),
            'symbol': symbol,
            'lot_size': lot_size,
            'entry_price': entry_price,
            'exit_price': exit_price,
            'type': trade_type,
            'profit': profit,
            'balance_after': self.current_balance
        }
        
        self.performance_history.append(trade_record)
        
        # Keep only last 100 trades
        if len(self.performance_history) > 100:
            self.performance_history = self.performance_history[-100:]
    
    def should_rebalance(self) -> bool:
        """Check if it's time to rebalance"""
        days_since_rebalance = (datetime.now() - self.last_rebalance).days
        return days_since_rebalance >= self.rebalance_frequency
    
    def rebalance_portfolio(self) -> Dict:
        """Perform portfolio rebalancing"""
        if not self.should_rebalance():
            return {"status": "No rebalancing needed"}
        
        old_base_risk = self.base_risk_percent
        growth_factor = self.current_balance / self.initial_balance
        
        # Adjust base risk based on account performance
        if growth_factor > 2.0:  # Doubled account
            self.base_risk_percent = min(2.5, self.base_risk_percent * 1.1)
        elif growth_factor > 1.5:  # 50% growth
            self.base_risk_percent = min(2.0, self.base_risk_percent * 1.05)
        elif growth_factor < 0.7:  # 30% loss
            self.base_risk_percent = max(0.5, self.base_risk_percent * 0.8)
        elif growth_factor < 0.85:  # 15% loss
            self.base_risk_percent = max(0.75, self.base_risk_percent * 0.9)
        
        self.last_rebalance = datetime.now()
        
        rebalance_result = {
            "timestamp": datetime.now().isoformat(),
            "previous_risk_percent": old_base_risk,
            "new_risk_percent": self.base_risk_percent,
            "account_growth": f"{((growth_factor - 1) * 100):.1f}%",
            "current_balance": self.current_balance,
            "performance_factor": self.get_recent_performance_factor()
        }
        
        return rebalance_result
    
    def get_recommendations(self) -> Dict:
        """Get current lot size recommendations for different symbols"""
        symbols = ['BTCUSD', 'EURUSD', 'XAUUSD', 'GBPUSD']
        recommendations = {}
        
        # Mock current prices (in real implementation, get from API)
        current_prices = {
            'BTCUSD': 115000,
            'EURUSD': 1.0850,
            'XAUUSD': 2650,
            'GBPUSD': 1.2750
        }
        
        for symbol in symbols:
            price = current_prices[symbol]
            lot_size = self.calculate_dynamic_lot_size(
                symbol, price, 50, self.get_recent_performance_factor()
            )
            
            recommendations[symbol] = {
                'recommended_lot_size': lot_size,
                'current_price': price,
                'risk_amount': self.current_balance * (self.base_risk_percent / 100),
                'max_loss': lot_size * 50  # Assuming 50 point stop loss
            }
        
        return recommendations
    
    def save_state(self, filename: str = 'rebalancer_state.json'):
        """Save rebalancer state to file"""
        state = {
            'initial_balance': self.initial_balance,
            'current_balance': self.current_balance,
            'base_risk_percent': self.base_risk_percent,
            'last_rebalance': self.last_rebalance.isoformat(),
            'performance_history': self.performance_history[-50:]  # Save last 50 trades
        }
        
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2)
    
    def load_state(self, filename: str = 'rebalancer_state.json'):
        """Load rebalancer state from file"""
        try:
            with open(filename, 'r') as f:
                state = json.load(f)
            
            self.initial_balance = state.get('initial_balance', self.initial_balance)
            self.current_balance = state.get('current_balance', self.current_balance)
            self.base_risk_percent = state.get('base_risk_percent', self.base_risk_percent)
            self.last_rebalance = datetime.fromisoformat(state.get('last_rebalance', 
                                                        datetime.now().isoformat()))
            self.performance_history = state.get('performance_history', [])
            
            return True
        except FileNotFoundError:
            return False

# Demo usage
if __name__ == "__main__":
    print("💰 Auto Lot Rebalancing System Demo")
    print("=" * 50)
    
    # Initialize rebalancer
    rebalancer = AutoLotRebalancer(initial_balance=5000)
    
    # Simulate some account growth
    rebalancer.update_balance(6500)  # 30% growth
    
    # Record some trades
    rebalancer.record_trade('BTCUSD', 0.05, 114000, 115000, 'BUY')  # Winning trade
    rebalancer.record_trade('EURUSD', 0.1, 1.0800, 1.0850, 'BUY')   # Winning trade
    rebalancer.record_trade('XAUUSD', 0.02, 2660, 2650, 'SELL')     # Losing trade
    
    # Get recommendations
    recommendations = rebalancer.get_recommendations()
    
    print("\n📊 Current Lot Size Recommendations:")
    for symbol, rec in recommendations.items():
        print(f"{symbol}: {rec['recommended_lot_size']:.3f} lots")
        print(f"   Risk Amount: ${rec['risk_amount']:.2f}")
        print(f"   Max Loss: ${rec['max_loss']:.2f}")
        print()
    
    # Check rebalancing
    rebalance_result = rebalancer.rebalance_portfolio()
    print("🔄 Rebalancing Result:")
    for key, value in rebalance_result.items():
        print(f"   {key}: {value}")
    
    # Save state
    rebalancer.save_state()
    print("\n✅ Rebalancer state saved!")
