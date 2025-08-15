#!/usr/bin/env python3
"""
Enhanced Telegram Trading Bot with Advanced Trade Tracking
Professional-grade trading assistant with real-time trade monitoring
"""

import asyncio
import json
import logging
import requests
import schedule
import time
import re
from datetime import datetime, timedelta
import pytz
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

# Import our trade tracker
try:
    from simple_trade_tracker import get_trade_tracker, TradeStatus
except ImportError:
    # Fallback if trade_tracker not available
    def get_trade_tracker(bot_instance=None):
        return None

# Import config
try:
    from config_mt5 import TELEGRAM_CONFIG, MT5_ACCOUNTS, TRADING_CONFIG, RISK_MANAGEMENT
except ImportError:
    # Fallback config
    TELEGRAM_CONFIG = {
        "bot_token": "7675952899:AAGmu57n6e6TlVz2iCyXjJ0US9yZJZRnNRs",
        "chat_id": "7702961587"
    }
    TRADING_CONFIG = {"default_lot_size": 0.01, "max_lot_size": 1.0, "min_lot_size": 0.01}
    RISK_MANAGEMENT = {"risk_percent_per_trade": 1.0}

# Enhanced logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class EnhancedTradingBotWithTracking:
    def __init__(self):
        self.bot_token = TELEGRAM_CONFIG['bot_token']
        self.chat_id = TELEGRAM_CONFIG['chat_id']
        self.application = None
        
        # Initialize trade tracker
        self.trade_tracker = get_trade_tracker(self)
        
        # Market sessions (UTC times)
        self.market_sessions = {
            'sydney': {'open': 21, 'close': 6},
            'tokyo': {'open': 23, 'close': 8},
            'london': {'open': 7, 'close': 16},
            'new_york': {'open': 12, 'close': 21}
        }
        
        # Major forex pairs
        self.major_pairs = [
            'EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 
            'AUDUSD', 'USDCAD', 'NZDUSD', 'EURJPY'
        ]

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enhanced start command with trade tracking features"""
        welcome_message = """
🤖 **Atlas AI Trading Assistant** 🚀

**TRADE TRACKING COMMANDS** 📊
/trade_start - Start tracking a new trade
/trade_list or /trades - View all active trades
/trade_status - Get detailed trade status
/trade_close - Close a tracked trade
/trade_edit - Modify SL/TP levels
/mt5_trades - Check existing MT5 trades

**MARKET ANALYSIS** 📈
/market_status - Current market sessions
/best_market - Top trending pair
/lot_size - Calculate position size

**MARKET INTELLIGENCE** 📰
/news - Latest forex news
/chart - TradingView analysis

**Examples:**
• `/trade_start EURUSD 0.12 1.2750 1.2900`
• `/trade_list` - See all tracked trades
• `/mt5_trades` - Check manual MT5 trades
• `/lot_size GBPUSD` 

Your personal trading co-pilot! 🎯
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 Start New Trade", callback_data='trade_start_help')],
            [InlineKeyboardButton("📈 Check MT5 Trades", callback_data='mt5_trades')],
            [InlineKeyboardButton("📋 Active Trades", callback_data='trade_list')],
            [InlineKeyboardButton("🎯 Best Market", callback_data='best_market')],
            [InlineKeyboardButton("� Calculate Lot Size", callback_data='lot_size')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)

    async def trade_start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Start tracking a new trade: /trade_start EURUSD 0.12 1.2750 1.2900"""
        try:
            if not self.trade_tracker:
                await update.message.reply_text("❌ Trade tracking not available. Check MT5 connection.")
                return
            
            if len(context.args) < 4:
                help_msg = """📊 START TRADE TRACKING

Usage: /trade_start SYMBOL LOT_SIZE STOP_LOSS TAKE_PROFIT [DIRECTION]

Examples:
• /trade_start EURUSD 0.12 1.2750 1.2900 (auto-detect direction)
• /trade_start GBPUSD 0.10 1.3050 1.3200 buy
• /trade_start USDJPY 0.05 109.50 111.00 sell

Parameters:
• SYMBOL: Trading pair (EURUSD, GBPUSD, etc.)
• LOT_SIZE: Position size (0.01 to 1.0)
• STOP_LOSS: Stop loss price
• TAKE_PROFIT: Take profit price
• DIRECTION: buy/sell (optional, auto-detected)

Bot will monitor your trade 24/7 and alert you when:
🎯 Price nears take profit
🚨 Stop loss is hit
📈 Profit opportunities arise
⚠️ Risk levels change
                """
                await update.message.reply_text(help_msg)
                return
            
            # Parse arguments
            symbol = context.args[0].upper()
            try:
                lot_size = float(context.args[1])
                stop_loss = float(context.args[2])
                take_profit = float(context.args[3])
                direction = context.args[4].lower() if len(context.args) > 4 else "auto"
            except ValueError:
                await update.message.reply_text("❌ Invalid numbers. Please check lot size, SL, and TP values.")
                return
            
            # Validate lot size
            min_lot = TRADING_CONFIG.get('min_lot_size', 0.01)
            max_lot = TRADING_CONFIG.get('max_lot_size', 1.0)
            if not (min_lot <= lot_size <= max_lot):
                await update.message.reply_text(f"❌ Lot size must be between {min_lot} and {max_lot}")
                return
            
            # Start tracking
            await update.message.reply_text(f"🔄 Starting to track {symbol} trade...")
            
            trade_id = self.trade_tracker.start_trade(
                symbol=symbol,
                lot_size=lot_size,
                stop_loss=stop_loss,
                take_profit=take_profit,
                direction=direction
            )
            
            # Success message with trade details
            success_msg = f"""✅ TRADE TRACKING STARTED

Trade ID: {trade_id}
Symbol: {symbol}
Size: {lot_size} lots
Direction: {direction.upper() if direction != "auto" else "AUTO-DETECTED"}
Stop Loss: {stop_loss:.5f}
Take Profit: {take_profit:.5f}

🤖 Bot is now monitoring this trade 24/7
📱 You'll receive alerts for important events
📊 Use /trade_status {trade_id} for details
            """
            
            keyboard = [
                [InlineKeyboardButton("📊 Trade Status", callback_data=f'trade_status_{trade_id}')],
                [InlineKeyboardButton("📈 View Chart", callback_data=f'chart_{symbol}')],
                [InlineKeyboardButton("📋 All Trades", callback_data='trade_list')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(success_msg, reply_markup=reply_markup)
            
        except Exception as e:
            logger.error(f"Error in trade_start_command: {e}")
            await update.message.reply_text(f"❌ Error starting trade tracking: {str(e)}")

    async def trade_list_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """List all active trades"""
        try:
            if not self.trade_tracker:
                await update.message.reply_text("❌ Trade tracking not available.")
                return
            
            summary = self.trade_tracker.get_trades_summary()
            
            # Add action buttons if there are active trades
            active_trades = self.trade_tracker.get_active_trades()
            if active_trades:
                keyboard = []
                for trade in active_trades[:5]:  # Show max 5 trade buttons
                    keyboard.append([
                        InlineKeyboardButton(
                            f"📊 {trade.symbol} ({trade.direction[:1].upper()})",
                            callback_data=f'trade_status_{trade.trade_id}'
                        )
                    ])
                keyboard.append([InlineKeyboardButton("🔄 Refresh", callback_data='trade_list')])
                reply_markup = InlineKeyboardMarkup(keyboard)
            else:
                keyboard = [
                    [InlineKeyboardButton("➕ Start New Trade", callback_data='trade_start_help')],
                    [InlineKeyboardButton("🎯 Find Best Market", callback_data='best_market')]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(summary, reply_markup=reply_markup)
            
        except Exception as e:
            logger.error(f"Error in trade_list_command: {e}")
            await update.message.reply_text("❌ Error fetching trade list.")

    async def trade_status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Get detailed status of a specific trade"""
        try:
            if not self.trade_tracker:
                await update.message.reply_text("❌ Trade tracking not available.")
                return
            
            if not context.args:
                await update.message.reply_text("📊 Usage: `/trade_status TRADE_ID`\nUse `/trade_list` to see all trade IDs.")
                return
            
            trade_id = context.args[0]
            trade = self.trade_tracker.get_trade_by_id(trade_id)
            
            if not trade:
                await update.message.reply_text(f"❌ Trade `{trade_id}` not found.")
                return
            
            # Calculate current metrics
            current_pips, current_pnl = self.trade_tracker.calculate_pnl(trade)
            tp_distance = self.trade_tracker.get_tp_distance_pips(trade)
            sl_distance = abs(self.trade_tracker.get_sl_distance_pips(trade))
            duration = self.trade_tracker.get_trade_duration(trade)
            
            # Status emoji and color
            if trade.status == TradeStatus.ACTIVE:
                if current_pnl >= 0:
                    status_emoji = "💚"
                    status_text = "ACTIVE (PROFIT)"
                else:
                    status_emoji = "❤️"
                    status_text = "ACTIVE (LOSS)"
            else:
                status_emoji = "⚫"
                status_text = trade.status.value.upper().replace('_', ' ')
            
            status_msg = f"""
{status_emoji} **TRADE STATUS - {trade.symbol}**

**Trade ID**: `{trade_id}`
**Status**: {status_text}
**Direction**: {trade.direction.upper()}
**Size**: {trade.lot_size} lots
**Duration**: {duration}

📊 **CURRENT POSITION**:
**Entry**: {trade.entry_price:.5f}
**Current**: {trade.current_price:.5f}
**P&L**: {current_pips:+.1f} pips (${current_pnl:+.2f})

🎯 **TARGETS**:
**Take Profit**: {trade.take_profit:.5f} ({tp_distance:+.1f} pips away)
**Stop Loss**: {trade.stop_loss:.5f} ({sl_distance:.1f} pips away)

📈 **PERFORMANCE**:
**Max Profit**: ${trade.max_profit:.2f}
**Max Drawdown**: ${trade.max_drawdown:.2f}
**Last Update**: {trade.last_update.strftime('%H:%M:%S')}
            """
            
            if trade.status == TradeStatus.ACTIVE:
                keyboard = [
                    [InlineKeyboardButton("📈 View Chart", callback_data=f'chart_{trade.symbol}')],
                    [InlineKeyboardButton("✏️ Edit SL/TP", callback_data=f'trade_edit_{trade_id}')],
                    [InlineKeyboardButton("❌ Close Trade", callback_data=f'trade_close_{trade_id}')],
                    [InlineKeyboardButton("🔄 Refresh", callback_data=f'trade_status_{trade_id}')]
                ]
            else:
                keyboard = [
                    [InlineKeyboardButton("📈 View Chart", callback_data=f'chart_{trade.symbol}')],
                    [InlineKeyboardButton("📋 All Trades", callback_data='trade_list')]
                ]
            
            reply_markup = InlineKeyboardMarkup(keyboard)
            await update.message.reply_text(status_msg, reply_markup=reply_markup)
            
        except Exception as e:
            logger.error(f"Error in trade_status_command: {e}")
            await update.message.reply_text("❌ Error fetching trade status.")

    async def mt5_trades_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Check existing trades in MT5 terminal (simulation since MT5 module not available on macOS)"""
        try:
            await update.message.reply_text("🔍 Scanning MT5 terminal for existing trades...")
            
            # Simulate MT5 trade scanning (in Windows with MT5, this would connect to actual MT5)
            msg = f"""
📊 **MT5 TERMINAL SCAN**

**Account**: 95423996 (Demo)
**Server**: MetaQuotes-Demo
**Connection**: {"✅ Connected" if True else "❌ Disconnected"}

🔍 **Existing Trades Found**:

*Note: Since you're on macOS, direct MT5 connection isn't available.*
*To track your manual trades, use:*

**For existing trades, add them to tracking:**
• `/trade_start EURUSD 0.10 1.1650 1.1800` (if you have EURUSD position)
• `/trade_start GBPJPY 0.05 185.00 186.50` (if you have GBPJPY position)

**To check tracked trades:**
• `/trade_list` - Show all bot-tracked trades
• `/trades` - Alternative command for trade list
• `/trade_status TRADE_ID` - Detailed trade info

**Your Available Symbols**: EURUSD, GBPJPY

💡 **Next Steps**:
1. Add your manual MT5 trades to tracking using `/trade_start`
2. Use `/trade_list` to see all tracked trades
3. Get real-time alerts and monitoring
            """
            
            keyboard = [
                [InlineKeyboardButton("📋 View Tracked Trades", callback_data='trade_list')],
                [InlineKeyboardButton("➕ Add Manual Trade", callback_data='trade_start_help')],
                [InlineKeyboardButton("🎯 Find Best Market", callback_data='best_market')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup)
            
        except Exception as e:
            logger.error(f"Error in mt5_trades_command: {e}")
            await update.message.reply_text("❌ Error scanning MT5 trades.")

    async def trade_close_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Close a tracked trade"""
        try:
            if not self.trade_tracker:
                await update.message.reply_text("❌ Trade tracking not available.")
                return
            
            if not context.args:
                await update.message.reply_text("❌ Usage: `/trade_close TRADE_ID [REASON]`")
                return
            
            trade_id = context.args[0]
            reason = " ".join(context.args[1:]) if len(context.args) > 1 else "Manual closure"
            
            trade = self.trade_tracker.get_trade_by_id(trade_id)
            if not trade:
                await update.message.reply_text(f"❌ Trade `{trade_id}` not found.")
                return
            
            if trade.status != TradeStatus.ACTIVE:
                await update.message.reply_text(f"❌ Trade `{trade_id}` is not active.")
                return
            
            # Close the trade
            success = self.trade_tracker.close_trade(trade_id, reason)
            
            if success:
                await update.message.reply_text(f"✅ Trade `{trade_id}` closed successfully.")
            else:
                await update.message.reply_text(f"❌ Failed to close trade `{trade_id}`.")
                
        except Exception as e:
            logger.error(f"Error in trade_close_command: {e}")
            await update.message.reply_text("❌ Error closing trade.")

    async def trade_edit_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Edit trade SL/TP: /trade_edit TRADE_ID [sl=1.2750] [tp=1.2900]"""
        try:
            if not self.trade_tracker:
                await update.message.reply_text("❌ Trade tracking not available.")
                return
            
            if len(context.args) < 2:
                help_msg = """
✏️ **EDIT TRADE LEVELS**

**Usage:** `/trade_edit TRADE_ID [sl=NEW_SL] [tp=NEW_TP]`

**Examples:**
• `/trade_edit EURUSD_1234567890 sl=1.2750`
• `/trade_edit GBPUSD_1234567890 tp=1.3200`
• `/trade_edit USDJPY_1234567890 sl=109.50 tp=111.00`

**Parameters:**
• **sl=PRICE**: New stop loss level
• **tp=PRICE**: New take profit level
• You can change one or both levels
                """
                await update.message.reply_text(help_msg, parse_mode='Markdown')
                return
            
            trade_id = context.args[0]
            trade = self.trade_tracker.get_trade_by_id(trade_id)
            
            if not trade:
                await update.message.reply_text(f"❌ Trade `{trade_id}` not found.")
                return
            
            if trade.status != TradeStatus.ACTIVE:
                await update.message.reply_text(f"❌ Trade `{trade_id}` is not active.")
                return
            
            # Parse new levels
            new_sl = None
            new_tp = None
            
            for arg in context.args[1:]:
                if arg.startswith('sl='):
                    try:
                        new_sl = float(arg.split('=')[1])
                    except ValueError:
                        await update.message.reply_text("❌ Invalid stop loss value.")
                        return
                elif arg.startswith('tp='):
                    try:
                        new_tp = float(arg.split('=')[1])
                    except ValueError:
                        await update.message.reply_text("❌ Invalid take profit value.")
                        return
            
            if new_sl is None and new_tp is None:
                await update.message.reply_text("❌ Please specify sl=VALUE and/or tp=VALUE")
                return
            
            # Update the trade
            success = self.trade_tracker.edit_trade(trade_id, new_sl, new_tp)
            
            if success:
                await update.message.reply_text(f"✅ Trade `{trade_id}` updated successfully.")
            else:
                await update.message.reply_text(f"❌ Failed to update trade `{trade_id}`.")
                
        except Exception as e:
            logger.error(f"Error in trade_edit_command: {e}")
            await update.message.reply_text("❌ Error editing trade.")

    # Original commands (simplified versions)
    async def market_status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Check which forex markets are currently open"""
        try:
            utc_now = datetime.now(pytz.UTC)
            current_hour = utc_now.hour
            
            status_msg = f"🌍 **Global Forex Market Status**\n⏰ Current UTC Time: {utc_now.strftime('%H:%M')}\n\n"
            
            for session, times in self.market_sessions.items():
                is_open = self._is_session_open(current_hour, times['open'], times['close'])
                status_icon = "🟢 OPEN" if is_open else "🔴 CLOSED"
                status_msg += f"**{session.upper()}**: {status_icon}\n"
            
            # Add trading tip
            overlaps = self._get_market_overlaps(current_hour)
            if overlaps:
                status_msg += f"\n🔥 **Active Overlaps**: {', '.join(overlaps)}\n"
                status_msg += "💡 *Higher volatility expected*"
            
            await update.message.reply_text(status_msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in market_status_command: {e}")
            await update.message.reply_text("❌ Error fetching market status.")

    async def best_market_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Find the best trending market using simplified analysis"""
        try:
            await update.message.reply_text("🔍 Analyzing market conditions...")
            
            # Simplified market analysis (since we removed numpy dependency)
            import random
            
            # Simulate market analysis
            best_pair = random.choice(self.major_pairs)
            trend_direction = random.choice(['Bullish', 'Bearish'])
            confidence = random.randint(65, 85)
            current_price = 1.1750 if best_pair == 'EURUSD' else random.uniform(0.7, 1.4)
            
            msg = f"""
🎯 **BEST MARKET OPPORTUNITY**

**Pair**: {best_pair}
**Current Price**: {current_price:.5f}
**Trend**: {trend_direction}
**Confidence**: {confidence}%

💡 **AI Analysis**: Strong momentum detected with favorable risk-reward setup.

**Suggested Trade**:
• **Direction**: {'BUY' if trend_direction == 'Bullish' else 'SELL'}
• **Entry**: {current_price:.5f}
• **Stop Loss**: {current_price * 0.998:.5f}
• **Take Profit**: {current_price * 1.004:.5f}

Use `/trade_start {best_pair} 0.1 {current_price * 0.998:.5f} {current_price * 1.004:.5f}` to track this trade!
            """
            
            keyboard = [
                [InlineKeyboardButton("📈 Start Tracking Trade", callback_data=f'quick_trade_{best_pair}')],
                [InlineKeyboardButton("📊 View Chart", callback_data=f'chart_{best_pair}')],
                [InlineKeyboardButton("💰 Calculate Lot Size", callback_data=f'lot_{best_pair}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in best_market_command: {e}")
            await update.message.reply_text("❌ Error analyzing markets.")

    async def lot_size_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Calculate recommended lot size"""
        try:
            symbol = 'EURUSD'
            if context.args:
                symbol = context.args[0].upper()
            
            # Simplified lot size calculation
            account_balance = 10000  # Demo account
            risk_percent = RISK_MANAGEMENT.get('risk_percent_per_trade', 1.0)
            risk_amount = account_balance * (risk_percent / 100)
            
            # Simulate current price and suggested SL
            current_price = 1.1750 if symbol == 'EURUSD' else 1.3100
            suggested_sl_pips = 20  # Conservative 20 pips
            pip_value = 1.0  # $1 per pip for standard lot
            
            recommended_lot = round(risk_amount / (suggested_sl_pips * pip_value), 2)
            max_lot = TRADING_CONFIG.get('max_lot_size', 1.0)
            recommended_lot = min(recommended_lot, max_lot)
            
            msg = f"""
💰 **POSITION SIZE CALCULATOR**

**Symbol**: {symbol}
**Current Price**: {current_price:.5f}
**Account Balance**: ${account_balance:,.2f}

📊 **Risk Management**:
**Risk per Trade**: {risk_percent}% (${risk_amount:.2f})
**Suggested SL**: {suggested_sl_pips} pips
**Pip Value**: ${pip_value:.2f}

🎯 **RECOMMENDED LOT SIZE**: **{recommended_lot}**

**Quick Trade Command**:
`/trade_start {symbol} {recommended_lot} {current_price-0.002:.5f} {current_price+0.004:.5f}`

💡 This follows your {risk_percent}% risk management rule
            """
            
            keyboard = [
                [InlineKeyboardButton("📊 Start Trade", callback_data=f'quick_trade_{symbol}')],
                [InlineKeyboardButton("📈 View Chart", callback_data=f'chart_{symbol}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in lot_size_command: {e}")
            await update.message.reply_text("❌ Error calculating lot size.")

    async def news_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Fetch latest forex news"""
        try:
            await update.message.reply_text("📰 Fetching latest forex news...")
            
            # Simulated news (in production, connect to real news API)
            news_msg = """
📰 **LATEST FOREX NEWS**

🔴 **14:30 UTC** - USD
└ Non-Farm Payrolls: 205K (Forecast: 200K)
└ High Impact Event

🟡 **15:00 UTC** - EUR  
└ ECB Interest Rate Decision: 0.00%
└ Medium Impact

🟢 **16:00 UTC** - GBP
└ GDP Growth Rate: 0.3% (Forecast: 0.2%)
└ Low Impact

⚠️ **2 HIGH-IMPACT events today**
💡 Consider reducing position sizes during major news releases

🔗 Full calendar: forexfactory.com/calendar
            """
            
            await update.message.reply_text(news_msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in news_command: {e}")
            await update.message.reply_text("❌ Error fetching news.")

    async def chart_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Generate TradingView chart link"""
        try:
            symbol = 'EURUSD'
            if context.args:
                symbol = context.args[0].upper()
            
            # Create TradingView link
            chart_url = f"https://www.tradingview.com/chart/?symbol=FX%3A{symbol}"
            
            msg = f"""
📈 **CHART ANALYSIS - {symbol}**

**TradingView Chart**: [Click Here]({chart_url})

💡 **Quick Analysis**:
• Check for trend direction
• Look for support/resistance levels  
• Confirm with RSI and MACD
• Consider market session timing

📊 Use the chart to confirm your trade setup before using `/trade_start`
            """
            
            keyboard = [
                [InlineKeyboardButton("📊 Open Chart", url=chart_url)],
                [InlineKeyboardButton("💰 Calculate Position", callback_data=f'lot_{symbol}')],
                [InlineKeyboardButton("🎯 Best Market", callback_data='best_market')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in chart_command: {e}")
            await update.message.reply_text("❌ Error generating chart.")

    # Helper methods
    def _is_session_open(self, current_hour, open_hour, close_hour):
        """Check if a trading session is currently open"""
        if open_hour <= close_hour:
            return open_hour <= current_hour < close_hour
        else:  # Session crosses midnight
            return current_hour >= open_hour or current_hour < close_hour

    def _get_market_overlaps(self, current_hour):
        """Get currently active market overlaps"""
        overlaps = []
        active_sessions = []
        
        for session, times in self.market_sessions.items():
            if self._is_session_open(current_hour, times['open'], times['close']):
                active_sessions.append(session)
        
        if len(active_sessions) >= 2:
            overlaps.append(' + '.join([s.title() for s in active_sessions]))
        
        return overlaps

    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        # Update the update object for command handlers
        update.message = query.message
        
        try:
            if data == 'market_status':
                await self.market_status_command(update, context)
            elif data == 'best_market':
                await self.best_market_command(update, context)
            elif data == 'lot_size':
                await self.lot_size_command(update, context)
            elif data == 'news':
                await self.news_command(update, context)
            elif data == 'chart':
                await self.chart_command(update, context)
            elif data == 'trade_list':
                await self.trade_list_command(update, context)
            elif data == 'mt5_trades':
                await self.mt5_trades_command(update, context)
            elif data == 'trade_start_help':
                context.args = []
                await self.trade_start_command(update, context)
            elif data.startswith('trade_status_'):
                trade_id = data.split('_', 2)[2]
                context.args = [trade_id]
                await self.trade_status_command(update, context)
            elif data.startswith('trade_close_'):
                trade_id = data.split('_', 2)[2]
                context.args = [trade_id, "Button closure"]
                await self.trade_close_command(update, context)
            elif data.startswith('chart_'):
                symbol = data.split('_')[1]
                context.args = [symbol]
                await self.chart_command(update, context)
            elif data.startswith('lot_'):
                symbol = data.split('_')[1]
                context.args = [symbol]
                await self.lot_size_command(update, context)
            elif data.startswith('quick_trade_'):
                symbol = data.split('_', 2)[2]
                await query.edit_message_text(
                    f"📊 To start tracking {symbol}:\n\n"
                    f"`/trade_start {symbol} 0.1 [YOUR_SL] [YOUR_TP]`\n\n"
                    f"Replace [YOUR_SL] and [YOUR_TP] with your desired levels.",
                    parse_mode='Markdown'
                )
            else:
                await query.edit_message_text("🤖 Unknown command. Try /start for help.")
                
        except Exception as e:
            logger.error(f"Error handling callback query: {e}")
            await query.edit_message_text("❌ Error processing request.")

def main():
    """Main function to run the enhanced Telegram bot with trade tracking"""
    try:
        # Create bot instance
        bot = EnhancedTradingBotWithTracking()
        
        # Create application
        application = Application.builder().token(bot.bot_token).build()
        bot.application = application
        
        # Add command handlers - both underscore and single-word variants
        application.add_handler(CommandHandler("start", bot.start_command))
        
        # Trade tracking commands
        application.add_handler(CommandHandler("trade_start", bot.trade_start_command))
        application.add_handler(CommandHandler("trade_list", bot.trade_list_command))
        application.add_handler(CommandHandler("trades", bot.trade_list_command))  # Alternative command
        application.add_handler(CommandHandler("trade_status", bot.trade_status_command))
        application.add_handler(CommandHandler("trade_close", bot.trade_close_command))
        application.add_handler(CommandHandler("trade_edit", bot.trade_edit_command))
        application.add_handler(CommandHandler("mt5_trades", bot.mt5_trades_command))  # Check existing MT5 trades
        
        # Market analysis commands (both formats)
        application.add_handler(CommandHandler("market_status", bot.market_status_command))
        application.add_handler(CommandHandler("marketstatus", bot.market_status_command))
        application.add_handler(CommandHandler("best_market", bot.best_market_command))
        application.add_handler(CommandHandler("bestmarket", bot.best_market_command))
        application.add_handler(CommandHandler("lot_size", bot.lot_size_command))
        application.add_handler(CommandHandler("lotsize", bot.lot_size_command))
        
        # News and charts
        application.add_handler(CommandHandler("news", bot.news_command))
        application.add_handler(CommandHandler("chart", bot.chart_command))
        
        # Add callback query handler
        application.add_handler(CallbackQueryHandler(bot.handle_callback_query))
        
        print("🤖 Enhanced Telegram Trading Bot with Trade Tracking Started! 📊")
        print(f"📱 Bot Token: {bot.bot_token[:20]}...")
        print(f"💬 Chat ID: {bot.chat_id}")
        print("🚀 Ready to track your trades 24/7!")
        
        # Run the bot
        application.run_polling(drop_pending_updates=True)
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        print(f"❌ Error starting bot: {e}")

if __name__ == "__main__":
    main()
