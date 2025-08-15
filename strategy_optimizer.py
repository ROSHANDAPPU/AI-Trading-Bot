#!/usr/bin/env python3
"""
🧠 AI Strategy Optimization Engine
Auto-adjusts trading parameters for optimal performance
"""

import numpy as np
import json
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Optional
import itertools

class StrategyOptimizer:
    def __init__(self):
        self.optimization_history = []
        self.current_parameters = {
            'rsi_period': 14,
            'rsi_oversold': 30,
            'rsi_overbought': 70,
            'sma_short_period': 10,
            'sma_long_period': 20,
            'bb_period': 20,
            'bb_std_dev': 2.0,
            'macd_fast': 12,
            'macd_slow': 26,
            'macd_signal': 9,
            'ai_confidence_threshold': 0.70,
            'stop_loss_points': 100,
            'take_profit_points': 200
        }
        
        self.parameter_ranges = {
            'rsi_period': (10, 21),
            'rsi_oversold': (20, 35),
            'rsi_overbought': (65, 80),
            'sma_short_period': (5, 15),
            'sma_long_period': (15, 30),
            'bb_period': (15, 25),
            'bb_std_dev': (1.5, 2.5),
            'macd_fast': (8, 16),
            'macd_slow': (20, 32),
            'macd_signal': (7, 12),
            'ai_confidence_threshold': (0.60, 0.85),
            'stop_loss_points': (50, 150),
            'take_profit_points': (100, 300)
        }
        
        self.performance_metrics = {
            'total_trades': 0,
            'winning_trades': 0,
            'total_profit': 0.0,
            'max_drawdown': 0.0,
            'sharpe_ratio': 0.0,
            'win_rate': 0.0,
            'avg_profit_per_trade': 0.0
        }
        
        self.optimization_frequency = 14  # Days between optimizations
        self.last_optimization = datetime.now() - timedelta(days=14)
        
    def calculate_fitness_score(self, metrics: Dict) -> float:
        """
        Calculate fitness score for parameter set
        Higher score = better performance
        """
        if metrics['total_trades'] < 10:
            return 0.0  # Need minimum trades for evaluation
        
        win_rate = metrics['win_rate']
        profit_factor = max(0, metrics['total_profit'] / max(1, abs(metrics['total_profit'])))
        sharpe = metrics.get('sharpe_ratio', 0)
        drawdown_penalty = 1 - (metrics['max_drawdown'] / 100)  # Penalize high drawdown
        
        # Weighted fitness score
        fitness = (
            win_rate * 0.3 +                    # 30% weight on win rate
            profit_factor * 0.25 +              # 25% weight on profit factor
            sharpe * 0.2 +                      # 20% weight on Sharpe ratio
            drawdown_penalty * 0.15 +           # 15% weight on drawdown control
            min(metrics['avg_profit_per_trade'], 100) * 0.1  # 10% weight on avg profit
        )
        
        return max(0, fitness)
    
    def generate_parameter_variations(self, base_params: Dict, num_variations: int = 50) -> List[Dict]:
        """Generate parameter variations for testing"""
        variations = []
        
        for _ in range(num_variations):
            variation = base_params.copy()
            
            # Randomly adjust 2-4 parameters
            params_to_adjust = np.random.choice(
                list(self.parameter_ranges.keys()), 
                size=np.random.randint(2, 5), 
                replace=False
            )
            
            for param in params_to_adjust:
                min_val, max_val = self.parameter_ranges[param]
                
                if isinstance(min_val, int):
                    variation[param] = np.random.randint(min_val, max_val + 1)
                else:
                    variation[param] = np.random.uniform(min_val, max_val)
                    variation[param] = round(variation[param], 2)
            
            variations.append(variation)
        
        return variations
    
    def simulate_strategy_performance(self, parameters: Dict, trade_history: List[Dict]) -> Dict:
        """
        Simulate strategy performance with given parameters
        Uses historical trade data to evaluate parameter effectiveness
        """
        if not trade_history:
            return self.performance_metrics.copy()
        
        simulated_trades = []
        total_profit = 0
        winning_trades = 0
        max_balance = 5000
        current_balance = 5000
        max_drawdown = 0
        
        for trade in trade_history:
            # Apply parameter-based filtering
            confidence = trade.get('ai_confidence', 0.5)
            
            # Skip trade if confidence below threshold
            if confidence < parameters['ai_confidence_threshold']:
                continue
            
            # Simulate trade execution with new parameters
            entry_price = trade['entry_price']
            market_direction = trade.get('direction', 'BUY')
            
            # Calculate exit based on new stop loss/take profit
            stop_loss = parameters['stop_loss_points']
            take_profit = parameters['take_profit_points']
            
            # Simplified simulation (in real implementation, use full market data)
            if market_direction == 'BUY':
                # Simulate price movement
                price_change = np.random.normal(0, 50)  # Random walk
                
                if price_change <= -stop_loss:
                    profit = -stop_loss
                elif price_change >= take_profit:
                    profit = take_profit
                else:
                    profit = price_change * 0.7  # Partial profit
            else:  # SELL
                price_change = np.random.normal(0, 50)
                
                if price_change >= stop_loss:
                    profit = -stop_loss
                elif price_change <= -take_profit:
                    profit = take_profit
                else:
                    profit = -price_change * 0.7
            
            # Update metrics
            total_profit += profit
            current_balance += profit
            
            if profit > 0:
                winning_trades += 1
            
            # Track drawdown
            if current_balance > max_balance:
                max_balance = current_balance
            
            drawdown = ((max_balance - current_balance) / max_balance) * 100
            max_drawdown = max(max_drawdown, drawdown)
            
            simulated_trades.append({
                'profit': profit,
                'balance': current_balance,
                'confidence': confidence
            })
        
        # Calculate final metrics
        total_trades = len(simulated_trades)
        win_rate = (winning_trades / max(total_trades, 1)) * 100
        avg_profit = total_profit / max(total_trades, 1)
        
        # Simple Sharpe ratio calculation
        if simulated_trades:
            profits = [t['profit'] for t in simulated_trades]
            sharpe_ratio = np.mean(profits) / max(np.std(profits), 1)
        else:
            sharpe_ratio = 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'total_profit': total_profit,
            'max_drawdown': max_drawdown,
            'sharpe_ratio': sharpe_ratio,
            'win_rate': win_rate,
            'avg_profit_per_trade': avg_profit
        }
    
    def optimize_parameters(self, trade_history: List[Dict]) -> Dict:
        """
        Main optimization function using genetic algorithm approach
        """
        print("🧠 Starting Strategy Optimization...")
        
        if len(trade_history) < 30:
            return {
                "status": "insufficient_data",
                "message": "Need at least 30 trades for optimization",
                "current_parameters": self.current_parameters
            }
        
        # Generate parameter variations
        variations = self.generate_parameter_variations(self.current_parameters, 100)
        
        # Test each variation
        results = []
        for i, params in enumerate(variations):
            performance = self.simulate_strategy_performance(params, trade_history)
            fitness = self.calculate_fitness_score(performance)
            
            results.append({
                'parameters': params,
                'performance': performance,
                'fitness': fitness
            })
            
            if (i + 1) % 20 == 0:
                print(f"   Tested {i + 1}/100 parameter sets...")
        
        # Sort by fitness score
        results.sort(key=lambda x: x['fitness'], reverse=True)
        
        # Get best performing parameters
        best_result = results[0]
        
        if best_result['fitness'] > self.calculate_fitness_score(self.performance_metrics):
            # Update parameters if improvement found
            old_params = self.current_parameters.copy()
            self.current_parameters = best_result['parameters'].copy()
            self.performance_metrics = best_result['performance'].copy()
            
            optimization_result = {
                "status": "optimized",
                "improvement": best_result['fitness'] - self.calculate_fitness_score(self.performance_metrics),
                "old_parameters": old_params,
                "new_parameters": self.current_parameters,
                "performance_improvement": {
                    "win_rate": f"{best_result['performance']['win_rate']:.1f}%",
                    "total_profit": f"${best_result['performance']['total_profit']:.2f}",
                    "max_drawdown": f"{best_result['performance']['max_drawdown']:.1f}%",
                    "sharpe_ratio": f"{best_result['performance']['sharpe_ratio']:.2f}"
                },
                "top_5_results": results[:5]
            }
        else:
            optimization_result = {
                "status": "no_improvement",
                "message": "Current parameters are already optimal",
                "current_fitness": self.calculate_fitness_score(self.performance_metrics),
                "best_tested_fitness": best_result['fitness'],
                "current_parameters": self.current_parameters
            }
        
        # Record optimization
        self.optimization_history.append({
            "timestamp": datetime.now().isoformat(),
            "result": optimization_result,
            "trades_analyzed": len(trade_history)
        })
        
        self.last_optimization = datetime.now()
        
        return optimization_result
    
    def should_optimize(self) -> bool:
        """Check if optimization should be performed"""
        days_since_optimization = (datetime.now() - self.last_optimization).days
        return days_since_optimization >= self.optimization_frequency
    
    def get_parameter_suggestions(self) -> Dict:
        """Get AI-powered parameter suggestions based on market conditions"""
        suggestions = {}
        
        # Market volatility adjustments
        high_volatility_adjustments = {
            'stop_loss_points': self.current_parameters['stop_loss_points'] * 1.2,
            'take_profit_points': self.current_parameters['take_profit_points'] * 1.3,
            'ai_confidence_threshold': min(0.80, self.current_parameters['ai_confidence_threshold'] + 0.05)
        }
        
        low_volatility_adjustments = {
            'stop_loss_points': self.current_parameters['stop_loss_points'] * 0.8,
            'take_profit_points': self.current_parameters['take_profit_points'] * 0.9,
            'ai_confidence_threshold': max(0.60, self.current_parameters['ai_confidence_threshold'] - 0.05)
        }
        
        suggestions['high_volatility'] = {**self.current_parameters, **high_volatility_adjustments}
        suggestions['low_volatility'] = {**self.current_parameters, **low_volatility_adjustments}
        suggestions['trend_following'] = {
            **self.current_parameters,
            'sma_short_period': 8,
            'sma_long_period': 25,
            'rsi_oversold': 25,
            'rsi_overbought': 75
        }
        suggestions['mean_reversion'] = {
            **self.current_parameters,
            'rsi_oversold': 35,
            'rsi_overbought': 65,
            'bb_std_dev': 1.8
        }
        
        return suggestions
    
    def save_optimization_state(self, filename: str = 'optimization_state.json'):
        """Save optimization state to file"""
        state = {
            'current_parameters': self.current_parameters,
            'performance_metrics': self.performance_metrics,
            'last_optimization': self.last_optimization.isoformat(),
            'optimization_history': self.optimization_history[-10:]  # Keep last 10
        }
        
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2)
    
    def load_optimization_state(self, filename: str = 'optimization_state.json'):
        """Load optimization state from file"""
        try:
            with open(filename, 'r') as f:
                state = json.load(f)
            
            self.current_parameters = state.get('current_parameters', self.current_parameters)
            self.performance_metrics = state.get('performance_metrics', self.performance_metrics)
            self.last_optimization = datetime.fromisoformat(
                state.get('last_optimization', datetime.now().isoformat())
            )
            self.optimization_history = state.get('optimization_history', [])
            
            return True
        except FileNotFoundError:
            return False

# Demo usage
if __name__ == "__main__":
    print("🧠 Strategy Optimization Engine Demo")
    print("=" * 50)
    
    optimizer = StrategyOptimizer()
    
    # Mock trade history
    mock_trades = []
    for i in range(50):
        mock_trades.append({
            'entry_price': 115000 + np.random.normal(0, 1000),
            'ai_confidence': np.random.uniform(0.5, 0.9),
            'direction': np.random.choice(['BUY', 'SELL']),
            'profit': np.random.normal(25, 50)
        })
    
    print("📊 Current Parameters:")
    for param, value in optimizer.current_parameters.items():
        print(f"   {param}: {value}")
    
    # Run optimization
    result = optimizer.optimize_parameters(mock_trades)
    
    print(f"\n🎯 Optimization Result: {result['status']}")
    if result['status'] == 'optimized':
        print("✅ Parameters improved!")
        print("\n📈 Performance Improvement:")
        for metric, value in result['performance_improvement'].items():
            print(f"   {metric}: {value}")
    
    # Get market-specific suggestions
    suggestions = optimizer.get_parameter_suggestions()
    print(f"\n💡 Parameter Suggestions for Different Market Conditions:")
    for condition, params in suggestions.items():
        print(f"\n{condition.upper()}:")
        print(f"   Stop Loss: {params['stop_loss_points']} points")
        print(f"   Take Profit: {params['take_profit_points']} points")
        print(f"   AI Confidence: {params['ai_confidence_threshold']:.2f}")
    
    optimizer.save_optimization_state()
    print("\n✅ Optimization state saved!")
