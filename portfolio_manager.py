#!/usr/bin/env python3
"""
🏛️ Portfolio Management System
Manages diversified portfolio across multiple asset classes
"""

import json
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import MetaTrader5 as mt5

class PortfolioManager:
    def __init__(self):
        self.portfolio = {
            'forex': {
                'symbols': ['EURUSD', 'GBPUSD', 'USDJPY', 'AUDUSD', 'USDCAD'],
                'allocation': 0.40,  # 40% of portfolio
                'positions': {},
                'performance': {'total_return': 0, 'trades': 0}
            },
            'crypto': {
                'symbols': ['BTCUSD', 'ETHUSD', 'ADAUSD', 'DOTUSD'],
                'allocation': 0.25,  # 25% of portfolio
                'positions': {},
                'performance': {'total_return': 0, 'trades': 0}
            },
            'commodities': {
                'symbols': ['XAUUSD', 'XAGUSD', 'USOIL', 'UKOIL'],
                'allocation': 0.20,  # 20% of portfolio
                'positions': {},
                'performance': {'total_return': 0, 'trades': 0}
            },
            'indices': {
                'symbols': ['US30', 'US500', 'NAS100', 'GER40', 'UK100'],
                'allocation': 0.15,  # 15% of portfolio
                'positions': {},
                'performance': {'total_return': 0, 'trades': 0}
            }
        }
        
        self.risk_management = {
            'max_portfolio_risk': 0.02,  # 2% total portfolio risk
            'max_sector_risk': 0.008,    # 0.8% per sector
            'max_single_position': 0.003, # 0.3% per position
            'correlation_threshold': 0.7,  # Max correlation between positions
            'var_confidence': 0.95        # Value at Risk confidence level
        }
        
        self.rebalancing = {
            'frequency': 'weekly',
            'threshold': 0.05,  # Rebalance if allocation drifts >5%
            'last_rebalance': datetime.now(),
            'auto_enabled': True
        }
        
        self.performance_tracking = {
            'start_date': datetime.now(),
            'total_invested': 0,
            'current_value': 0,
            'daily_returns': [],
            'monthly_returns': [],
            'sharpe_ratio': 0,
            'max_drawdown': 0,
            'win_rate': 0
        }
        
    def get_portfolio_status(self) -> Dict:
        """Get comprehensive portfolio status"""
        total_positions = 0
        total_value = 0
        sector_performance = {}
        
        for sector, config in self.portfolio.items():
            sector_positions = len(config['positions'])
            sector_value = sum(pos.get('current_value', 0) for pos in config['positions'].values())
            
            total_positions += sector_positions
            total_value += sector_value
            
            sector_performance[sector] = {
                'positions': sector_positions,
                'value': sector_value,
                'allocation_actual': sector_value / max(total_value, 1),
                'allocation_target': config['allocation'],
                'performance': config['performance']
            }
        
        return {
            'total_positions': total_positions,
            'total_value': total_value,
            'sectors': sector_performance,
            'risk_metrics': self.calculate_portfolio_risk(),
            'rebalancing_needed': self.needs_rebalancing(),
            'last_updated': datetime.now().isoformat()
        }
    
    def calculate_portfolio_risk(self) -> Dict:
        """Calculate comprehensive portfolio risk metrics"""
        positions = []
        for sector_config in self.portfolio.values():
            positions.extend(sector_config['positions'].values())
        
        if not positions:
            return {'var_95': 0, 'expected_shortfall': 0, 'portfolio_beta': 1, 'correlation_risk': 'low'}
        
        # Simplified risk calculations (in production, use actual market data)
        position_values = [pos.get('current_value', 0) for pos in positions]
        position_weights = np.array(position_values) / sum(position_values) if sum(position_values) > 0 else []
        
        # Mock volatilities and correlations
        volatilities = np.random.uniform(0.15, 0.35, len(positions))  # 15-35% annual volatility
        correlation_matrix = np.random.uniform(0.1, 0.6, (len(positions), len(positions)))
        np.fill_diagonal(correlation_matrix, 1.0)
        
        # Portfolio volatility
        if len(position_weights) > 0:
            portfolio_variance = np.dot(position_weights, np.dot(correlation_matrix * np.outer(volatilities, volatilities), position_weights))
            portfolio_vol = np.sqrt(portfolio_variance)
        else:
            portfolio_vol = 0
        
        # Value at Risk (95% confidence)
        var_95 = 1.645 * portfolio_vol * np.sqrt(1/252)  # Daily VaR
        
        # Expected Shortfall (Conditional VaR)
        expected_shortfall = var_95 * 1.3  # Simplified calculation
        
        # Portfolio Beta (relative to market)
        portfolio_beta = np.random.uniform(0.8, 1.2)  # Mock beta
        
        # Correlation risk assessment
        max_correlation = np.max(correlation_matrix[correlation_matrix < 1.0]) if len(correlation_matrix) > 0 else 0
        correlation_risk = 'high' if max_correlation > 0.7 else 'medium' if max_correlation > 0.5 else 'low'
        
        return {
            'var_95': var_95,
            'expected_shortfall': expected_shortfall,
            'portfolio_volatility': portfolio_vol,
            'portfolio_beta': portfolio_beta,
            'correlation_risk': correlation_risk,
            'max_correlation': max_correlation,
            'diversification_ratio': len(set([pos.get('sector', 'unknown') for pos in positions])) / max(len(positions), 1)
        }
    
    def optimize_allocation(self, expected_returns: Dict, risk_tolerance: str = 'moderate') -> Dict:
        """
        Optimize portfolio allocation using Modern Portfolio Theory
        """
        risk_multipliers = {
            'conservative': 0.5,
            'moderate': 1.0,
            'aggressive': 1.5
        }
        
        risk_mult = risk_multipliers.get(risk_tolerance, 1.0)
        
        # Base allocations adjusted for risk tolerance
        optimized_allocation = {}
        
        for sector, config in self.portfolio.items():
            base_allocation = config['allocation']
            sector_return = expected_returns.get(sector, 0.08)  # Default 8% expected return
            sector_vol = {
                'forex': 0.12,
                'crypto': 0.45,
                'commodities': 0.25,
                'indices': 0.18
            }.get(sector, 0.20)
            
            # Adjust allocation based on risk-return profile
            risk_adjusted_weight = (sector_return / sector_vol) * risk_mult
            optimized_allocation[sector] = base_allocation * (1 + risk_adjusted_weight * 0.2)
        
        # Normalize to sum to 1
        total_weight = sum(optimized_allocation.values())
        optimized_allocation = {k: v/total_weight for k, v in optimized_allocation.items()}
        
        return {
            'optimized_allocation': optimized_allocation,
            'risk_tolerance': risk_tolerance,
            'expected_portfolio_return': sum(expected_returns.get(sector, 0.08) * weight 
                                           for sector, weight in optimized_allocation.items()),
            'allocation_changes': {
                sector: optimized_allocation[sector] - self.portfolio[sector]['allocation']
                for sector in self.portfolio.keys()
            }
        }
    
    def needs_rebalancing(self) -> bool:
        """Check if portfolio needs rebalancing"""
        if not self.rebalancing['auto_enabled']:
            return False
        
        # Check time-based rebalancing
        days_since_rebalance = (datetime.now() - self.rebalancing['last_rebalance']).days
        frequency_days = {'daily': 1, 'weekly': 7, 'monthly': 30}.get(self.rebalancing['frequency'], 7)
        
        if days_since_rebalance >= frequency_days:
            return True
        
        # Check threshold-based rebalancing
        status = self.get_portfolio_status()
        for sector, performance in status['sectors'].items():
            drift = abs(performance['allocation_actual'] - performance['allocation_target'])
            if drift > self.rebalancing['threshold']:
                return True
        
        return False
    
    def execute_rebalancing(self, account_balance: float) -> Dict:
        """Execute portfolio rebalancing"""
        if not self.needs_rebalancing():
            return {'status': 'no_rebalancing_needed', 'message': 'Portfolio is within target allocations'}
        
        status = self.get_portfolio_status()
        rebalancing_trades = []
        
        for sector, performance in status['sectors'].items():
            target_value = account_balance * self.portfolio[sector]['allocation']
            current_value = performance['value']
            difference = target_value - current_value
            
            if abs(difference) > account_balance * 0.01:  # Only rebalance if >1% of account
                action = 'increase' if difference > 0 else 'decrease'
                amount = abs(difference)
                
                rebalancing_trades.append({
                    'sector': sector,
                    'action': action,
                    'amount': amount,
                    'percentage': (amount / account_balance) * 100,
                    'symbols': self.portfolio[sector]['symbols'][:2]  # Focus on top 2 symbols
                })
        
        self.rebalancing['last_rebalance'] = datetime.now()
        
        return {
            'status': 'rebalancing_executed',
            'trades': rebalancing_trades,
            'total_adjustments': len(rebalancing_trades),
            'rebalance_date': datetime.now().isoformat()
        }
    
    def add_position(self, symbol: str, sector: str, position_size: float, entry_price: float) -> bool:
        """Add new position to portfolio"""
        if sector not in self.portfolio:
            return False
        
        position_id = f"{symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        
        self.portfolio[sector]['positions'][position_id] = {
            'symbol': symbol,
            'size': position_size,
            'entry_price': entry_price,
            'current_price': entry_price,
            'current_value': position_size * entry_price,
            'unrealized_pnl': 0,
            'entry_time': datetime.now().isoformat(),
            'sector': sector
        }
        
        return True
    
    def update_position_prices(self) -> Dict:
        """Update all position prices (mock function - integrate with MT5)"""
        updates = {'updated_positions': 0, 'total_unrealized_pnl': 0}
        
        for sector_config in self.portfolio.values():
            for position_id, position in sector_config['positions'].items():
                # Mock price update (in production, get from MT5)
                price_change = np.random.normal(0, 0.02)  # ±2% random movement
                new_price = position['entry_price'] * (1 + price_change)
                
                position['current_price'] = new_price
                position['current_value'] = position['size'] * new_price
                position['unrealized_pnl'] = (new_price - position['entry_price']) * position['size']
                
                updates['updated_positions'] += 1
                updates['total_unrealized_pnl'] += position['unrealized_pnl']
        
        return updates
    
    def get_sector_recommendations(self) -> Dict:
        """Get AI-powered sector allocation recommendations"""
        # Mock market analysis (integrate with actual market data/sentiment)
        market_conditions = {
            'forex': {'trend': 'bullish', 'volatility': 'low', 'score': 7.5},
            'crypto': {'trend': 'volatile', 'volatility': 'high', 'score': 6.0},
            'commodities': {'trend': 'bearish', 'volatility': 'medium', 'score': 5.5},
            'indices': {'trend': 'bullish', 'volatility': 'low', 'score': 8.0}
        }
        
        recommendations = {}
        for sector, conditions in market_conditions.items():
            current_allocation = self.portfolio[sector]['allocation']
            score = conditions['score']
            
            if score >= 7.5:
                recommendation = 'increase'
                suggested_change = 0.05  # +5%
            elif score <= 5.5:
                recommendation = 'decrease'
                suggested_change = -0.03  # -3%
            else:
                recommendation = 'maintain'
                suggested_change = 0
            
            recommendations[sector] = {
                'current_allocation': current_allocation,
                'recommendation': recommendation,
                'suggested_change': suggested_change,
                'new_allocation': max(0.05, min(0.60, current_allocation + suggested_change)),
                'market_score': score,
                'reasoning': f"Market trend: {conditions['trend']}, Volatility: {conditions['volatility']}"
            }
        
        return recommendations
    
    def generate_portfolio_report(self) -> Dict:
        """Generate comprehensive portfolio report"""
        status = self.get_portfolio_status()
        risk_metrics = self.calculate_portfolio_risk()
        recommendations = self.get_sector_recommendations()
        
        # Calculate portfolio performance
        total_positions = sum(len(config['positions']) for config in self.portfolio.values())
        total_trades = sum(config['performance']['trades'] for config in self.portfolio.values())
        total_return = sum(config['performance']['total_return'] for config in self.portfolio.values())
        
        return {
            'report_date': datetime.now().isoformat(),
            'portfolio_summary': {
                'total_positions': total_positions,
                'total_value': status['total_value'],
                'total_trades': total_trades,
                'total_return': total_return,
                'return_percentage': (total_return / max(status['total_value'], 1)) * 100
            },
            'sector_breakdown': status['sectors'],
            'risk_analysis': risk_metrics,
            'rebalancing_status': {
                'needs_rebalancing': status['rebalancing_needed'],
                'last_rebalance': self.rebalancing['last_rebalance'].isoformat(),
                'auto_enabled': self.rebalancing['auto_enabled']
            },
            'recommendations': recommendations,
            'top_performers': self.get_top_performing_positions(),
            'risk_warnings': self.get_risk_warnings(risk_metrics)
        }
    
    def get_top_performing_positions(self, limit: int = 5) -> List[Dict]:
        """Get top performing positions across all sectors"""
        all_positions = []
        
        for sector, config in self.portfolio.items():
            for position_id, position in config['positions'].items():
                position_copy = position.copy()
                position_copy['position_id'] = position_id
                position_copy['return_pct'] = ((position['current_price'] - position['entry_price']) / position['entry_price']) * 100
                all_positions.append(position_copy)
        
        # Sort by return percentage
        all_positions.sort(key=lambda x: x['return_pct'], reverse=True)
        
        return all_positions[:limit]
    
    def get_risk_warnings(self, risk_metrics: Dict) -> List[str]:
        """Generate risk warnings based on current portfolio state"""
        warnings = []
        
        if risk_metrics['var_95'] > self.risk_management['max_portfolio_risk']:
            warnings.append(f"⚠️  Portfolio VaR ({risk_metrics['var_95']:.2%}) exceeds maximum risk limit")
        
        if risk_metrics['correlation_risk'] == 'high':
            warnings.append("⚠️  High correlation detected between positions - consider diversification")
        
        if risk_metrics['diversification_ratio'] < 0.3:
            warnings.append("⚠️  Low diversification - portfolio concentrated in few sectors")
        
        # Check sector concentration
        status = self.get_portfolio_status()
        for sector, performance in status['sectors'].items():
            if performance['allocation_actual'] > 0.5:
                warnings.append(f"⚠️  Over-concentration in {sector} sector ({performance['allocation_actual']:.1%})")
        
        return warnings
    
    def save_portfolio_state(self, filename: str = 'portfolio_state.json'):
        """Save portfolio state to file"""
        state = {
            'portfolio': self.portfolio,
            'risk_management': self.risk_management,
            'rebalancing': {
                **self.rebalancing,
                'last_rebalance': self.rebalancing['last_rebalance'].isoformat()
            },
            'performance_tracking': {
                **self.performance_tracking,
                'start_date': self.performance_tracking['start_date'].isoformat()
            }
        }
        
        with open(filename, 'w') as f:
            json.dump(state, f, indent=2)

# Demo usage
if __name__ == "__main__":
    print("🏛️ Portfolio Management System Demo")
    print("=" * 50)
    
    portfolio_manager = PortfolioManager()
    
    # Add some mock positions
    portfolio_manager.add_position('EURUSD', 'forex', 10000, 1.0850)
    portfolio_manager.add_position('BTCUSD', 'crypto', 0.1, 45000)
    portfolio_manager.add_position('XAUUSD', 'commodities', 1, 2000)
    portfolio_manager.add_position('US500', 'indices', 2, 4500)
    
    # Update prices
    portfolio_manager.update_position_prices()
    
    # Get portfolio status
    status = portfolio_manager.get_portfolio_status()
    print("📊 Portfolio Status:")
    print(f"   Total Positions: {status['total_positions']}")
    print(f"   Total Value: ${status['total_value']:,.2f}")
    print(f"   Rebalancing Needed: {status['rebalancing_needed']}")
    
    # Show sector breakdown
    print("\n🎯 Sector Allocation:")
    for sector, performance in status['sectors'].items():
        actual = performance['allocation_actual'] * 100
        target = performance['allocation_target'] * 100
        print(f"   {sector.upper()}: {actual:.1f}% (Target: {target:.1f}%)")
    
    # Risk analysis
    risk = portfolio_manager.calculate_portfolio_risk()
    print(f"\n⚠️  Risk Metrics:")
    print(f"   Daily VaR (95%): {risk['var_95']:.2%}")
    print(f"   Portfolio Beta: {risk['portfolio_beta']:.2f}")
    print(f"   Correlation Risk: {risk['correlation_risk']}")
    
    # Get recommendations
    recommendations = portfolio_manager.get_sector_recommendations()
    print("\n💡 Sector Recommendations:")
    for sector, rec in recommendations.items():
        print(f"   {sector.upper()}: {rec['recommendation']} ({rec['market_score']}/10)")
    
    # Generate full report
    report = portfolio_manager.generate_portfolio_report()
    print(f"\n📈 Portfolio Return: {report['portfolio_summary']['return_percentage']:.2f}%")
    
    if report['risk_warnings']:
        print("\n⚠️  Risk Warnings:")
        for warning in report['risk_warnings']:
            print(f"   {warning}")
    
    portfolio_manager.save_portfolio_state()
    print("\n✅ Portfolio state saved!")
