#!/usr/bin/env python3
"""
Advanced Trade Tracking System for Telegram Trading Bot
Real-time trade monitoring with intelligent notifications
"""

import asyncio
import json
import logging
import os
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
import MetaTrader5 as mt5
from dataclasses import dataclass, asdict
from enum import Enum
import threading

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TradeStatus(Enum):
    ACTIVE = "active"
    HIT_TP = "hit_tp"
    HIT_SL = "hit_sl"
    MANUALLY_CLOSED = "manually_closed"
    EXPIRED = "expired"

class AlertType(Enum):
    ENTRY_CONFIRMATION = "entry_confirmation"
    NEAR_TP = "near_tp"
    NEAR_SL = "near_sl"
    TP_HIT = "tp_hit"
    SL_HIT = "sl_hit"
    PROFIT_WARNING = "profit_warning"
    LOSS_WARNING = "loss_warning"
    HIGH_IMPACT_NEWS = "high_impact_news"

@dataclass
class TrackedTrade:
    trade_id: str
    symbol: str
    lot_size: float
    entry_price: float
    stop_loss: float
    take_profit: float
    direction: str  # "buy" or "sell"
    start_time: datetime
    status: TradeStatus
    current_price: float = 0.0
    current_pnl: float = 0.0
    current_pips: float = 0.0
    max_profit: float = 0.0
    max_drawdown: float = 0.0
    alerts_sent: List[str] = None
    mt5_ticket: Optional[int] = None
    last_update: datetime = None
    
    def __post_init__(self):
        if self.alerts_sent is None:
            self.alerts_sent = []
        if self.last_update is None:
            self.last_update = datetime.now()

class TradeTracker:
    def __init__(self, bot_instance=None):
        self.bot = bot_instance
        self.trades_file = "/Users/hilasmic/binance_bot/tracked_trades.json"
        self.active_trades: Dict[str, TrackedTrade] = {}
        self.monitoring_active = False
        self.monitor_thread = None
        self.update_interval = 5  # seconds
        
        # Load existing trades
        self.load_trades()
        
        # MT5 connection status
        self.mt5_connected = False
        self.init_mt5_connection()

    def init_mt5_connection(self):
        """Initialize MT5 connection for real-time price data"""
        try:
            if not mt5.initialize():
                logger.error("MT5 initialization failed")
                return False
            
            self.mt5_connected = True
            logger.info("MT5 connection established for trade tracking")
            return True
            
        except Exception as e:
            logger.error(f"MT5 connection error: {e}")
            self.mt5_connected = False
            return False

    def load_trades(self):
        """Load tracked trades from JSON file"""
        try:
            if os.path.exists(self.trades_file):
                with open(self.trades_file, 'r') as f:
                    trades_data = json.load(f)
                
                for trade_id, trade_dict in trades_data.items():
                    # Convert datetime strings back to datetime objects
                    trade_dict['start_time'] = datetime.fromisoformat(trade_dict['start_time'])
                    trade_dict['last_update'] = datetime.fromisoformat(trade_dict['last_update'])
                    trade_dict['status'] = TradeStatus(trade_dict['status'])
                    
                    self.active_trades[trade_id] = TrackedTrade(**trade_dict)
                
                logger.info(f"Loaded {len(self.active_trades)} tracked trades")
                
        except Exception as e:
            logger.error(f"Error loading trades: {e}")

    def save_trades(self):
        """Save tracked trades to JSON file"""
        try:
            trades_dict = {}
            for trade_id, trade in self.active_trades.items():
                trade_dict = asdict(trade)
                # Convert datetime objects to strings for JSON serialization
                trade_dict['start_time'] = trade.start_time.isoformat()
                trade_dict['last_update'] = trade.last_update.isoformat()
                trade_dict['status'] = trade.status.value
                trades_dict[trade_id] = trade_dict
            
            with open(self.trades_file, 'w') as f:
                json.dump(trades_dict, f, indent=2)
                
        except Exception as e:
            logger.error(f"Error saving trades: {e}")

    def start_trade(self, symbol: str, lot_size: float, stop_loss: float, 
                   take_profit: float, direction: str = "auto", entry_price: float = None) -> str:
        """
        Start tracking a new trade
        
        Args:
            symbol: Trading pair (e.g., "EURUSD")
            lot_size: Position size in lots
            stop_loss: Stop loss price
            take_profit: Take profit price
            direction: "buy", "sell", or "auto" (auto-detect from SL/TP)
            entry_price: Current entry price (if None, fetches from MT5)
        
        Returns:
            trade_id: Unique identifier for the trade
        """
        try:
            # Generate unique trade ID
            trade_id = f"{symbol}_{int(time.time())}"
            
            # Get current price if not provided
            if entry_price is None:
                entry_price = self.get_current_price(symbol)
                if entry_price is None:
                    raise ValueError(f"Could not fetch current price for {symbol}")
            
            # Auto-detect direction if not specified
            if direction == "auto":
                if stop_loss < entry_price < take_profit:
                    direction = "buy"
                elif take_profit < entry_price < stop_loss:
                    direction = "sell"
                else:
                    raise ValueError("Invalid SL/TP combination for auto-detection")
            
            # Validate trade parameters
            if not self.validate_trade_params(symbol, entry_price, stop_loss, take_profit, direction):
                raise ValueError("Invalid trade parameters")
            
            # Create trade object
            trade = TrackedTrade(
                trade_id=trade_id,
                symbol=symbol,
                lot_size=lot_size,
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                direction=direction,
                start_time=datetime.now(),
                status=TradeStatus.ACTIVE,
                current_price=entry_price
            )
            
            # Add to tracking
            self.active_trades[trade_id] = trade
            self.save_trades()
            
            # Start monitoring if not already active
            if not self.monitoring_active:
                self.start_monitoring()
            
            # Send confirmation
            asyncio.create_task(self.send_trade_alert(
                trade, AlertType.ENTRY_CONFIRMATION,
                f"✅ Started tracking {symbol} trade\n"
                f"📊 Entry: {entry_price:.5f}\n"
                f"🛡️ SL: {stop_loss:.5f}\n"
                f"🎯 TP: {take_profit:.5f}\n"
                f"📈 Direction: {direction.upper()}\n"
                f"💰 Size: {lot_size} lots"
            ))
            
            logger.info(f"Started tracking trade {trade_id}")
            return trade_id
            
        except Exception as e:
            logger.error(f"Error starting trade tracking: {e}")
            raise

    def validate_trade_params(self, symbol: str, entry: float, sl: float, tp: float, direction: str) -> bool:
        """Validate trade parameters"""
        try:
            # Check if prices are positive
            if any(price <= 0 for price in [entry, sl, tp]):
                return False
            
            # Check direction consistency
            if direction == "buy":
                return sl < entry < tp
            elif direction == "sell":
                return tp < entry < sl
            
            return False
            
        except Exception as e:
            logger.error(f"Error validating trade params: {e}")
            return False

    def get_current_price(self, symbol: str) -> Optional[float]:
        """Get current price from MT5"""
        try:
            if not self.mt5_connected:
                return None
            
            tick = mt5.symbol_info_tick(symbol)
            if tick is None:
                return None
            
            # Return bid price (for selling) - you might want to use ask for buying
            return tick.bid
            
        except Exception as e:
            logger.error(f"Error fetching price for {symbol}: {e}")
            return None

    def calculate_pnl(self, trade: TrackedTrade) -> Tuple[float, float]:
        """Calculate P&L in pips and monetary value"""
        try:
            if trade.current_price == 0:
                return 0.0, 0.0
            
            # Calculate pip difference
            pip_multiplier = 10000 if "JPY" not in trade.symbol else 100
            
            if trade.direction == "buy":
                pips = (trade.current_price - trade.entry_price) * pip_multiplier
            else:  # sell
                pips = (trade.entry_price - trade.current_price) * pip_multiplier
            
            # Calculate monetary P&L (simplified - actual calculation depends on account currency)
            pip_value = 1.0  # $1 per pip for standard lot on major pairs (simplified)
            if "JPY" in trade.symbol:
                pip_value = 0.01
            
            monetary_pnl = pips * pip_value * trade.lot_size
            
            return pips, monetary_pnl
            
        except Exception as e:
            logger.error(f"Error calculating P&L: {e}")
            return 0.0, 0.0

    def check_trade_alerts(self, trade: TrackedTrade):
        """Check if trade needs alerts"""
        try:
            current_pips, current_pnl = self.calculate_pnl(trade)
            trade.current_pips = current_pips
            trade.current_pnl = current_pnl
            
            # Update max profit/drawdown
            if current_pnl > trade.max_profit:
                trade.max_profit = current_pnl
            if current_pnl < 0 and abs(current_pnl) > trade.max_drawdown:
                trade.max_drawdown = abs(current_pnl)
            
            # Check for TP hit
            if self.is_tp_hit(trade):
                trade.status = TradeStatus.HIT_TP
                asyncio.create_task(self.send_trade_alert(
                    trade, AlertType.TP_HIT,
                    f"🎯 {trade.symbol} HIT TAKE PROFIT!\n"
                    f"💰 Profit: +{current_pips:.1f} pips (+${current_pnl:.2f})\n"
                    f"📈 Entry: {trade.entry_price:.5f} → {trade.current_price:.5f}\n"
                    f"✅ Close trade now in MT5!"
                ))
                return
            
            # Check for SL hit
            if self.is_sl_hit(trade):
                trade.status = TradeStatus.HIT_SL
                asyncio.create_task(self.send_trade_alert(
                    trade, AlertType.SL_HIT,
                    f"🚨 {trade.symbol} HIT STOP LOSS!\n"
                    f"💸 Loss: {current_pips:.1f} pips (-${abs(current_pnl):.2f})\n"
                    f"📉 Entry: {trade.entry_price:.5f} → {trade.current_price:.5f}\n"
                    f"❌ Trade should be closed automatically"
                ))
                return
            
            # Check for near TP (80% to target)
            if self.is_near_tp(trade, 0.8) and AlertType.NEAR_TP.value not in trade.alerts_sent:
                trade.alerts_sent.append(AlertType.NEAR_TP.value)
                asyncio.create_task(self.send_trade_alert(
                    trade, AlertType.NEAR_TP,
                    f"📈 {trade.symbol} is 80% to Take Profit!\n"
                    f"💰 Current: +{current_pips:.1f} pips (+${current_pnl:.2f})\n"
                    f"🎯 TP Distance: {self.get_tp_distance_pips(trade):.1f} pips\n"
                    f"💡 Consider taking partial profits?"
                ))
            
            # Check for profit warning (going back from profit)
            if (current_pnl > 0 and trade.max_profit > current_pnl * 1.5 and 
                AlertType.PROFIT_WARNING.value not in trade.alerts_sent):
                trade.alerts_sent.append(AlertType.PROFIT_WARNING.value)
                asyncio.create_task(self.send_trade_alert(
                    trade, AlertType.PROFIT_WARNING,
                    f"⚠️ {trade.symbol} profit declining!\n"
                    f"📉 Current: +{current_pips:.1f} pips (was +{trade.max_profit/current_pnl*current_pips:.1f})\n"
                    f"🤔 Consider locking in profits or adjusting SL?"
                ))
            
            # Check for significant loss (but not near SL)
            loss_threshold = -20  # -20 pips
            if (current_pips < loss_threshold and 
                AlertType.LOSS_WARNING.value not in trade.alerts_sent):
                trade.alerts_sent.append(AlertType.LOSS_WARNING.value)
                asyncio.create_task(self.send_trade_alert(
                    trade, AlertType.LOSS_WARNING,
                    f"⚠️ {trade.symbol} showing loss\n"
                    f"📉 Current: {current_pips:.1f} pips (-${abs(current_pnl):.2f})\n"
                    f"🛡️ SL Distance: {abs(self.get_sl_distance_pips(trade)):.1f} pips\n"
                    f"🤔 Review trade or adjust SL?"
                ))
            
        except Exception as e:
            logger.error(f"Error checking trade alerts: {e}")

    def is_tp_hit(self, trade: TrackedTrade) -> bool:
        """Check if take profit was hit"""
        if trade.direction == "buy":
            return trade.current_price >= trade.take_profit
        else:
            return trade.current_price <= trade.take_profit

    def is_sl_hit(self, trade: TrackedTrade) -> bool:
        """Check if stop loss was hit"""
        if trade.direction == "buy":
            return trade.current_price <= trade.stop_loss
        else:
            return trade.current_price >= trade.stop_loss

    def is_near_tp(self, trade: TrackedTrade, percentage: float) -> bool:
        """Check if price is near take profit (percentage of the way there)"""
        try:
            if trade.direction == "buy":
                total_distance = trade.take_profit - trade.entry_price
                current_distance = trade.current_price - trade.entry_price
            else:
                total_distance = trade.entry_price - trade.take_profit
                current_distance = trade.entry_price - trade.current_price
            
            if total_distance <= 0:
                return False
            
            progress = current_distance / total_distance
            return progress >= percentage
            
        except Exception as e:
            logger.error(f"Error checking near TP: {e}")
            return False

    def get_tp_distance_pips(self, trade: TrackedTrade) -> float:
        """Get distance to TP in pips"""
        pip_multiplier = 10000 if "JPY" not in trade.symbol else 100
        
        if trade.direction == "buy":
            return (trade.take_profit - trade.current_price) * pip_multiplier
        else:
            return (trade.current_price - trade.take_profit) * pip_multiplier

    def get_sl_distance_pips(self, trade: TrackedTrade) -> float:
        """Get distance to SL in pips"""
        pip_multiplier = 10000 if "JPY" not in trade.symbol else 100
        
        if trade.direction == "buy":
            return (trade.current_price - trade.stop_loss) * pip_multiplier
        else:
            return (trade.stop_loss - trade.current_price) * pip_multiplier

    async def send_trade_alert(self, trade: TrackedTrade, alert_type: AlertType, message: str):
        """Send alert via Telegram bot"""
        try:
            if self.bot:
                # Add trade tracking buttons
                from telegram import InlineKeyboardButton, InlineKeyboardMarkup
                
                keyboard = [
                    [InlineKeyboardButton("📊 Trade Status", callback_data=f'trade_status_{trade.trade_id}')],
                    [InlineKeyboardButton("📈 Chart", callback_data=f'chart_{trade.symbol}')],
                    [InlineKeyboardButton("✏️ Edit Trade", callback_data=f'trade_edit_{trade.trade_id}')],
                    [InlineKeyboardButton("❌ Close Trade", callback_data=f'trade_close_{trade.trade_id}')]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await self.bot.application.bot.send_message(
                    chat_id=self.bot.chat_id,
                    text=message,
                    reply_markup=reply_markup
                )
            else:
                logger.info(f"Trade Alert: {message}")
                
        except Exception as e:
            logger.error(f"Error sending trade alert: {e}")

    def start_monitoring(self):
        """Start the trade monitoring thread"""
        if self.monitoring_active:
            return
        
        self.monitoring_active = True
        self.monitor_thread = threading.Thread(target=self._monitor_loop, daemon=True)
        self.monitor_thread.start()
        logger.info("Trade monitoring started")

    def stop_monitoring(self):
        """Stop the trade monitoring thread"""
        self.monitoring_active = False
        if self.monitor_thread:
            self.monitor_thread.join(timeout=5)
        logger.info("Trade monitoring stopped")

    def _monitor_loop(self):
        """Main monitoring loop"""
        while self.monitoring_active:
            try:
                active_trade_count = 0
                
                for trade_id, trade in list(self.active_trades.items()):
                    if trade.status == TradeStatus.ACTIVE:
                        # Update current price
                        current_price = self.get_current_price(trade.symbol)
                        if current_price:
                            trade.current_price = current_price
                            trade.last_update = datetime.now()
                            
                            # Check for alerts
                            self.check_trade_alerts(trade)
                            active_trade_count += 1
                
                # Save trades after updates
                if active_trade_count > 0:
                    self.save_trades()
                else:
                    # No active trades, can reduce monitoring frequency
                    time.sleep(self.update_interval * 2)
                    continue
                
                time.sleep(self.update_interval)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                time.sleep(10)  # Wait longer on error

    def get_active_trades(self) -> List[TrackedTrade]:
        """Get list of active trades"""
        return [trade for trade in self.active_trades.values() 
                if trade.status == TradeStatus.ACTIVE]

    def get_trade_by_id(self, trade_id: str) -> Optional[TrackedTrade]:
        """Get trade by ID"""
        return self.active_trades.get(trade_id)

    def close_trade(self, trade_id: str, reason: str = "manual") -> bool:
        """Manually close a trade"""
        try:
            trade = self.get_trade_by_id(trade_id)
            if not trade:
                return False
            
            trade.status = TradeStatus.MANUALLY_CLOSED
            
            # Send closure notification
            current_pips, current_pnl = self.calculate_pnl(trade)
            profit_symbol = "💰" if current_pnl >= 0 else "💸"
            
            asyncio.create_task(self.send_trade_alert(
                trade, AlertType.ENTRY_CONFIRMATION,  # Reusing alert type
                f"❌ {trade.symbol} trade closed manually\n"
                f"{profit_symbol} Result: {current_pips:+.1f} pips (${current_pnl:+.2f})\n"
                f"⏱️ Duration: {self.get_trade_duration(trade)}\n"
                f"📝 Reason: {reason}"
            ))
            
            self.save_trades()
            logger.info(f"Trade {trade_id} closed manually")
            return True
            
        except Exception as e:
            logger.error(f"Error closing trade: {e}")
            return False

    def edit_trade(self, trade_id: str, new_sl: float = None, new_tp: float = None) -> bool:
        """Edit trade SL/TP levels"""
        try:
            trade = self.get_trade_by_id(trade_id)
            if not trade or trade.status != TradeStatus.ACTIVE:
                return False
            
            old_sl = trade.stop_loss
            old_tp = trade.take_profit
            
            if new_sl is not None:
                trade.stop_loss = new_sl
            if new_tp is not None:
                trade.take_profit = new_tp
            
            # Reset relevant alerts
            trade.alerts_sent = [alert for alert in trade.alerts_sent 
                               if alert not in [AlertType.NEAR_TP.value, AlertType.PROFIT_WARNING.value]]
            
            # Send edit notification
            asyncio.create_task(self.send_trade_alert(
                trade, AlertType.ENTRY_CONFIRMATION,
                f"✏️ {trade.symbol} trade updated\n"
                f"🛡️ SL: {old_sl:.5f} → {trade.stop_loss:.5f}\n"
                f"🎯 TP: {old_tp:.5f} → {trade.take_profit:.5f}\n"
                f"📊 Current: {trade.current_price:.5f}"
            ))
            
            self.save_trades()
            logger.info(f"Trade {trade_id} updated")
            return True
            
        except Exception as e:
            logger.error(f"Error editing trade: {e}")
            return False

    def get_trade_duration(self, trade: TrackedTrade) -> str:
        """Get formatted trade duration"""
        duration = datetime.now() - trade.start_time
        hours = duration.total_seconds() // 3600
        minutes = (duration.total_seconds() % 3600) // 60
        
        if hours > 0:
            return f"{int(hours)}h {int(minutes)}m"
        else:
            return f"{int(minutes)}m"

    def get_trades_summary(self) -> str:
        """Get summary of all tracked trades"""
        try:
            active_trades = self.get_active_trades()
            
            if not active_trades:
                return "📊 No active trades being tracked"
            
            summary = f"📊 **TRACKED TRADES SUMMARY**\n\n"
            total_pnl = 0
            
            for trade in active_trades:
                current_pips, current_pnl = self.calculate_pnl(trade)
                total_pnl += current_pnl
                
                profit_emoji = "💚" if current_pnl >= 0 else "❤️"
                
                summary += f"{profit_emoji} **{trade.symbol}** ({trade.direction.upper()})\n"
                summary += f"└ {current_pips:+.1f} pips (${current_pnl:+.2f})\n"
                summary += f"└ {self.get_trade_duration(trade)} ago\n\n"
            
            total_emoji = "💰" if total_pnl >= 0 else "💸"
            summary += f"{total_emoji} **Total P&L: ${total_pnl:+.2f}**"
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting trades summary: {e}")
            return "❌ Error generating summary"

    def cleanup_old_trades(self, days: int = 7):
        """Remove old completed trades"""
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            trades_to_remove = []
            
            for trade_id, trade in self.active_trades.items():
                if (trade.status != TradeStatus.ACTIVE and 
                    trade.last_update < cutoff_date):
                    trades_to_remove.append(trade_id)
            
            for trade_id in trades_to_remove:
                del self.active_trades[trade_id]
            
            if trades_to_remove:
                self.save_trades()
                logger.info(f"Cleaned up {len(trades_to_remove)} old trades")
                
        except Exception as e:
            logger.error(f"Error cleaning up trades: {e}")

# Global instance
trade_tracker = None

def get_trade_tracker(bot_instance=None):
    """Get global trade tracker instance"""
    global trade_tracker
    if trade_tracker is None:
        trade_tracker = TradeTracker(bot_instance)
    return trade_tracker
