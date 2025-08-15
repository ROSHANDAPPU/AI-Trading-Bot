#!/usr/bin/env python3
"""
Enhanced Telegram Trading Bot - Simplified Version
Professional-grade trading assistant with AI-powered commands
"""

import asyncio
import json
import logging
import requests
import time
from datetime import datetime, timedelta
import random
import math
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes
from config_mt5 import TELEGRAM_CONFIG, MT5_ACCOUNTS, TRADING_CONFIG, RISK_MANAGEMENT

# Enhanced logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class EnhancedTradingBot:
    def __init__(self):
        self.bot_token = TELEGRAM_CONFIG['bot_token']
        self.chat_id = TELEGRAM_CONFIG['chat_id']
        
        # Market sessions (UTC times)
        self.market_sessions = {
            'sydney': {'open': 21, 'close': 6},
            'tokyo': {'open': 23, 'close': 8},
            'london': {'open': 7, 'close': 16},
            'new_york': {'open': 12, 'close': 21}
        }
        
        # Major forex pairs for analysis
        self.major_pairs = [
            'EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 
            'AUDUSD', 'USDCAD', 'NZDUSD', 'EURJPY'
        ]

    async def start_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Enhanced start command with full menu"""
        welcome_message = """
🤖 **Atlas AI Trading Assistant** 🚀

Professional trading commands at your fingertips:

📊 **Market Analysis**
/market_status - Current market sessions
/best_market - Top trending pair right now

💰 **Trading Calculations** 
/lot_size - Calculate position size
/risk - Current trade risk analysis
/stop_loss - AI-suggested stop loss
/take_profit - Optimal take profit

📰 **Market Intelligence**
/news - Latest forex news

📈 **Charts & Signals**
/chart - TradingView link for best opportunity

Type any command to get started! 🎯

**Examples:**
• /market_status
• /best_market  
• /lot_size EURUSD
• /chart GBPUSD
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 Market Status", callback_data='market_status')],
            [InlineKeyboardButton("🎯 Best Market", callback_data='best_market')],
            [InlineKeyboardButton("💰 Calculate Lot Size", callback_data='lot_size')],
            [InlineKeyboardButton("📰 Latest News", callback_data='news')],
            [InlineKeyboardButton("📈 Get Chart", callback_data='chart')]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup, parse_mode='Markdown')

    async def market_status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Check which forex markets are currently open"""
        try:
            utc_now = datetime.utcnow()
            current_hour = utc_now.hour
            
            status_msg = f"🌍 **Global Forex Market Status**\n⏰ Current UTC Time: {utc_now.strftime('%H:%M')}\n\n"
            
            for session, times in self.market_sessions.items():
                is_open = self._is_session_open(current_hour, times['open'], times['close'])
                status_icon = "🟢 OPEN" if is_open else "🔴 CLOSED"
                
                # Calculate next open/close time
                if is_open:
                    next_event = f"Closes at {times['close']:02d}:00 UTC"
                else:
                    next_event = f"Opens at {times['open']:02d}:00 UTC"
                
                status_msg += f"**{session.upper()}**: {status_icon}\n└ {next_event}\n\n"
            
            # Add market overlap information
            overlaps = self._get_market_overlaps(current_hour)
            if overlaps:
                status_msg += f"🔥 **Active Overlaps**: {', '.join(overlaps)}\n"
                status_msg += "💡 *Higher volatility expected during overlaps*\n\n"
            
            # Add best trading times
            status_msg += "⭐ **Best Trading Hours (UTC)**:\n"
            status_msg += "• 08:00-12:00 (London Morning)\n"
            status_msg += "• 13:00-17:00 (London-NY Overlap)\n"
            status_msg += "• 01:00-04:00 (Tokyo-Sydney Overlap)"
            
            await update.message.reply_text(status_msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in market_status_command: {e}")
            await update.message.reply_text("❌ Error fetching market status. Please try again.")

    async def best_market_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Find the best trending market using AI analysis"""
        try:
            await update.message.reply_text("🔍 Analyzing market conditions... Please wait.")
            
            # Get live market data
            market_data = await self._fetch_market_data()
            
            if not market_data:
                await update.message.reply_text("❌ Unable to fetch market data. Please try again.")
                return
            
            # Analyze each major pair
            best_pair = await self._analyze_best_market(market_data)
            
            if not best_pair:
                await update.message.reply_text("❌ No clear trend detected. Market may be ranging.")
                return
            
            # Format the recommendation
            msg = f"""
🎯 **BEST MARKET OPPORTUNITY**

**Pair**: {best_pair['symbol']}
**Current Price**: {best_pair['price']:.5f}
**24h Change**: {best_pair['change']:+.2f}%
**Trend**: {best_pair['trend']} ({best_pair['strength']})
**Volatility**: {best_pair['volatility']}

💡 **AI Analysis**:
{best_pair['analysis']}

**Recommended Action**: {best_pair['recommendation']}
**Entry**: {best_pair['entry']:.5f}
**Stop Loss**: {best_pair['sl']:.5f}
**Take Profit**: {best_pair['tp']:.5f}

**Risk-Reward**: 1:{best_pair['rr_ratio']:.1f}
**Market Session**: {best_pair['session']}

Do you want to trade this now? Use /lot_size for position calculation.
            """
            
            # Add trading buttons
            keyboard = [
                [InlineKeyboardButton("📈 View Chart", callback_data=f'chart_{best_pair["symbol"]}')],
                [InlineKeyboardButton("💰 Calculate Lot Size", callback_data=f'lot_{best_pair["symbol"]}')],
                [InlineKeyboardButton("🔄 Refresh Analysis", callback_data='best_market')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in best_market_command: {e}")
            await update.message.reply_text("❌ Error analyzing markets. Please try again.")

    async def lot_size_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Calculate recommended lot size based on risk management"""
        try:
            # Get account balance (simulate MT5 account for now)
            account_balance = 10000  # Demo account balance
            risk_percent = RISK_MANAGEMENT['risk_percent_per_trade']
            
            # Parse symbol if provided
            symbol = 'EURUSD'  # Default
            if context.args:
                symbol = context.args[0].upper()
            
            # Get current market data for the symbol
            market_data = await self._get_symbol_data(symbol)
            
            if not market_data:
                await update.message.reply_text(f"❌ Unable to fetch data for {symbol}")
                return
            
            # Calculate ATR for stop loss
            atr = await self._calculate_atr(symbol)
            suggested_sl_pips = max(atr * 10000, 20)  # Minimum 20 pips
            
            # Calculate position size
            risk_amount = account_balance * (risk_percent / 100)
            pip_value = self._get_pip_value(symbol, account_balance)
            lot_size = round(risk_amount / (suggested_sl_pips * pip_value), 2)
            
            # Ensure lot size is within limits
            max_lot = TRADING_CONFIG['max_lot_size']
            min_lot = TRADING_CONFIG['min_lot_size']
            lot_size = max(min_lot, min(lot_size, max_lot))
            
            msg = f"""
💰 **POSITION SIZE CALCULATOR**

**Symbol**: {symbol}
**Current Price**: {market_data['price']:.5f}
**Account Balance**: ${account_balance:,.2f}

📊 **Risk Management**:
**Risk per Trade**: {risk_percent}% (${risk_amount:.2f})
**Suggested SL**: {suggested_sl_pips:.0f} pips
**Pip Value**: ${pip_value:.2f}

🎯 **RECOMMENDED LOT SIZE**: **{lot_size}**

**Max Risk**: ${lot_size * suggested_sl_pips * pip_value:.2f}
**Margin Required**: ${lot_size * market_data['price'] * 1000:.2f}

💡 **Safe Trading Guidelines**:
• Never risk more than {risk_percent}% per trade
• Use stop loss on every trade
• Consider market volatility
• Check economic calendar before trading

Ready to trade? Use /chart {symbol} to analyze first!
            """
            
            keyboard = [
                [InlineKeyboardButton("📈 View Chart", callback_data=f'chart_{symbol}')],
                [InlineKeyboardButton("🛡️ Set Stop Loss", callback_data=f'sl_{symbol}')],
                [InlineKeyboardButton("🎯 Set Take Profit", callback_data=f'tp_{symbol}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in lot_size_command: {e}")
            await update.message.reply_text("❌ Error calculating lot size. Please try again.")

    async def news_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Fetch latest forex news"""
        try:
            await update.message.reply_text("📰 Fetching latest forex news...")
            
            # Fetch news (simulated for demo)
            news_data = await self._fetch_forex_news()
            
            news_msg = "📰 **LATEST FOREX NEWS & EVENTS**\n\n"
            
            for item in news_data[:6]:  # Top 6 news items
                impact_emoji = self._get_impact_emoji(item['impact'])
                time_str = item['time'].strftime('%H:%M')
                
                news_msg += f"{impact_emoji} **{time_str}** - {item['currency']}\n"
                news_msg += f"└ {item['event']}\n"
                if item.get('forecast'):
                    news_msg += f"└ Forecast: {item['forecast']}\n"
                news_msg += "\n"
            
            # Add high-impact events warning
            high_impact = [item for item in news_data if item['impact'] == 'high']
            if high_impact:
                news_msg += f"⚠️ **{len(high_impact)} HIGH-IMPACT events today**\n"
                news_msg += "💡 *Consider reducing position sizes*\n\n"
            
            news_msg += "🔗 Full calendar: forexfactory.com/calendar"
            
            await update.message.reply_text(news_msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in news_command: {e}")
            await update.message.reply_text("❌ Error fetching news. Please try again.")

    async def chart_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Generate TradingView chart link for analysis"""
        try:
            # Get symbol from args or use best market
            symbol = 'EURUSD'
            if context.args:
                symbol = context.args[0].upper()
            else:
                # Get best market recommendation
                market_data = await self._fetch_market_data()
                if market_data:
                    best_pair = await self._analyze_best_market(market_data)
                    if best_pair:
                        symbol = best_pair['symbol']
            
            # Create TradingView link
            tv_symbol = self._convert_to_tradingview_symbol(symbol)
            chart_url = f"https://www.tradingview.com/chart/?symbol=FX%3A{tv_symbol}"
            
            # Get current market analysis
            analysis = await self._get_symbol_analysis(symbol)
            
            msg = f"""
📈 **CHART ANALYSIS - {symbol}**

**Current Price**: {analysis['price']:.5f}
**Trend**: {analysis['trend']}
**RSI (14)**: {analysis['rsi']:.1f} ({analysis['rsi_signal']})
**MACD**: {analysis['macd_signal']}

**Support**: {analysis['support']:.5f}
**Resistance**: {analysis['resistance']:.5f}

 **Analysis**: {analysis['recommendation']}

Use /lot_size {symbol} to calculate position size!
            """
            
            keyboard = [
                [InlineKeyboardButton("📊 Open Chart", url=chart_url)],
                [InlineKeyboardButton("💰 Calculate Position", callback_data=f'lot_{symbol}')],
                [InlineKeyboardButton("🔄 Refresh Analysis", callback_data=f'analyze_{symbol}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in chart_command: {e}")
            await update.message.reply_text("❌ Error generating chart. Please try again.")

    async def risk_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Calculate risk for next trade"""
        try:
            symbol = 'EURUSD'
            if context.args:
                symbol = context.args[0].upper()
            
            account_balance = 10000  # Demo balance
            risk_percent = RISK_MANAGEMENT['risk_percent_per_trade']
            max_daily_risk = RISK_MANAGEMENT['max_daily_risk']
            
            # Calculate daily risk used (simulate)
            daily_risk_used = round(random.uniform(1.0, 3.5), 1)
            
            risk_amount = account_balance * (risk_percent / 100)
            remaining_daily_risk = max_daily_risk - daily_risk_used
            
            msg = f"""
🛡️ **RISK ANALYSIS**

**Account Balance**: ${account_balance:,.2f}
**Risk per Trade**: {risk_percent}% (${risk_amount:.2f})

📊 **Daily Risk Management**:
**Max Daily Risk**: {max_daily_risk}%
**Used Today**: {daily_risk_used}%
**Remaining**: {remaining_daily_risk:.1f}%

**Symbol**: {symbol}
**Max Position Value**: ${risk_amount * 20:.2f} (1:20 leverage)
**Stop Loss Budget**: ${risk_amount:.2f}

💡 **Risk Status**: {"✅ SAFE TO TRADE" if remaining_daily_risk > risk_percent else "⚠️ DAILY LIMIT NEAR"}

**Recommendations**:
• Use stop loss on every trade
• Don't risk more than {risk_percent}% per trade
• Stop trading if daily loss > {max_daily_risk}%
• Consider reducing size during news events

Ready to calculate position? Use /lot_size {symbol}
            """
            
            await update.message.reply_text(msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in risk_command: {e}")
            await update.message.reply_text("❌ Error calculating risk. Please try again.")

    async def stop_loss_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Suggest stop loss based on volatility (ATR)"""
        try:
            symbol = 'EURUSD'
            if context.args:
                symbol = context.args[0].upper()
            
            # Get current price and ATR
            market_data = await self._get_symbol_data(symbol)
            atr = await self._calculate_atr(symbol)
            
            current_price = market_data['price']
            
            # Calculate stop loss levels
            conservative_sl = atr * 1.5
            moderate_sl = atr * 2.0
            aggressive_sl = atr * 2.5
            
            msg = f"""
🛡️ **STOP LOSS SUGGESTIONS - {symbol}**

**Current Price**: {current_price:.5f}
**ATR (14)**: {atr:.5f} ({atr*10000:.1f} pips)

📊 **Stop Loss Levels**:

**Conservative** (1.5 ATR):
• Long: {current_price - conservative_sl:.5f} ({conservative_sl*10000:.0f} pips)
• Short: {current_price + conservative_sl:.5f} ({conservative_sl*10000:.0f} pips)

**Moderate** (2.0 ATR):
• Long: {current_price - moderate_sl:.5f} ({moderate_sl*10000:.0f} pips)
• Short: {current_price + moderate_sl:.5f} ({moderate_sl*10000:.0f} pips)

**Aggressive** (2.5 ATR):
• Long: {current_price - aggressive_sl:.5f} ({aggressive_sl*10000:.0f} pips)
• Short: {current_price + aggressive_sl:.5f} ({aggressive_sl*10000:.0f} pips)

💡 **Recommendation**: Use **Moderate** (2.0 ATR) for balanced risk
⚠️ Always set stop loss before entering trade!

Use /take_profit {symbol} to set profit targets!
            """
            
            keyboard = [
                [InlineKeyboardButton("💰 Calculate Position Size", callback_data=f'lot_{symbol}')],
                [InlineKeyboardButton("🎯 Set Take Profit", callback_data=f'tp_{symbol}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in stop_loss_command: {e}")
            await update.message.reply_text("❌ Error calculating stop loss. Please try again.")

    async def take_profit_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Suggest take profit based on risk-reward ratio"""
        try:
            symbol = 'EURUSD'
            if context.args:
                symbol = context.args[0].upper()
            
            # Get current price and ATR
            market_data = await self._get_symbol_data(symbol)
            atr = await self._calculate_atr(symbol)
            
            current_price = market_data['price']
            stop_loss = atr * 2.0  # Using moderate SL
            
            # Calculate take profit levels for different RR ratios
            rr_ratios = [1.5, 2.0, 2.5, 3.0]
            
            msg = f"""
🎯 **TAKE PROFIT SUGGESTIONS - {symbol}**

**Current Price**: {current_price:.5f}
**Recommended SL**: {atr*2*10000:.0f} pips

📊 **Take Profit Levels**:

"""
            
            for rr in rr_ratios:
                tp_distance = stop_loss * rr
                long_tp = current_price + tp_distance
                short_tp = current_price - tp_distance
                
                msg += f"**Risk:Reward 1:{rr}**\n"
                msg += f"• Long TP: {long_tp:.5f} (+{tp_distance*10000:.0f} pips)\n"
                msg += f"• Short TP: {short_tp:.5f} (-{tp_distance*10000:.0f} pips)\n\n"
            
            msg += """
💡 **Recommendations**:
• **Scalping**: Use 1:1.5 ratio
• **Day Trading**: Use 1:2 ratio  
• **Swing Trading**: Use 1:2.5 or higher
• Consider taking 50% profit at 1:1 ratio
• Let remaining position run to full TP

⚠️ Always use stop loss with take profit!

Ready to trade? Use /chart to analyze first!
            """
            
            keyboard = [
                [InlineKeyboardButton("🛡️ Set Stop Loss", callback_data=f'sl_{symbol}')],
                [InlineKeyboardButton("💰 Calculate Position", callback_data=f'lot_{symbol}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await update.message.reply_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in take_profit_command: {e}")
            await update.message.reply_text("❌ Error calculating take profit. Please try again.")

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

    async def _fetch_market_data(self):
        """Fetch live market data for major pairs"""
        try:
            # Simulate market data with realistic price movements
            market_data = {}
            
            base_prices = {
                'EURUSD': 1.1700,
                'GBPUSD': 1.3100,
                'USDJPY': 110.50,
                'USDCHF': 0.9200,
                'AUDUSD': 0.7400,
                'USDCAD': 1.2500,
                'NZDUSD': 0.6800,
                'EURJPY': 129.24
            }
            
            for symbol, base_price in base_prices.items():
                # Add realistic price movement
                price_change = random.uniform(-0.002, 0.002)
                current_price = base_price + price_change
                
                # Calculate 24h change percentage
                change_percent = random.uniform(-1.5, 1.5)
                
                market_data[symbol] = {
                    'price': round(current_price, 5),
                    'change': round(change_percent, 2),
                    'volume': random.randint(1000, 5000),
                    'timestamp': datetime.utcnow()
                }
            
            return market_data
            
        except Exception as e:
            logger.error(f"Error fetching market data: {e}")
            return None

    async def _analyze_best_market(self, market_data):
        """Analyze markets and find the best trading opportunity"""
        try:
            best_score = 0
            best_pair = None
            
            for symbol, data in market_data.items():
                # Calculate trend strength
                change = abs(data['change'])
                volume_score = min(data['volume'] / 3000, 1.0)
                
                # Simulate technical indicators
                rsi = 50 + random.uniform(-20, 20)
                trend_strength = change * volume_score
                
                # Score based on trend and momentum
                score = trend_strength * (1 + volume_score)
                
                if score > best_score and 25 < rsi < 75:  # Avoid extreme levels
                    best_score = score
                    
                    # Determine trend direction
                    if data['change'] > 0.4:
                        trend = "Strong Uptrend"
                        strength = "High"
                    elif data['change'] > 0.2:
                        trend = "Moderate Uptrend"
                        strength = "Moderate"
                    elif data['change'] < -0.4:
                        trend = "Strong Downtrend"
                        strength = "High"
                    elif data['change'] < -0.2:
                        trend = "Moderate Downtrend"
                        strength = "Moderate"
                    else:
                        trend = "Ranging"
                        strength = "Low"
                    
                    # Calculate entry, SL, TP
                    atr = random.uniform(0.0015, 0.0025)  # Simulated ATR
                    entry = data['price']
                    
                    if data['change'] > 0:  # Uptrend
                        sl = entry - (atr * 2)
                        tp = entry + (atr * 4)
                        recommendation = "🟢 BUY"
                    else:  # Downtrend
                        sl = entry + (atr * 2)
                        tp = entry - (atr * 4)
                        recommendation = "🔴 SELL"
                    
                    best_pair = {
                        'symbol': symbol,
                        'price': data['price'],
                        'change': data['change'],
                        'trend': trend,
                        'strength': strength,
                        'analysis': f"Strong momentum with {volume_score*100:.0f}% volume confirmation. RSI: {rsi:.1f}",
                        'recommendation': recommendation,
                        'entry': entry,
                        'sl': sl,
                        'tp': tp,
                        'rr_ratio': abs(tp - entry) / abs(entry - sl),
                        'session': self._get_active_session(),
                        'volatility': "Normal" if atr < 0.002 else "High"
                    }
            
            return best_pair
            
        except Exception as e:
            logger.error(f"Error analyzing best market: {e}")
            return None

    def _get_active_session(self):
        """Get currently active trading session"""
        utc_now = datetime.utcnow()
        current_hour = utc_now.hour
        
        active_sessions = []
        for session, times in self.market_sessions.items():
            if self._is_session_open(current_hour, times['open'], times['close']):
                active_sessions.append(session.title())
        
        return " + ".join(active_sessions) if active_sessions else "Pre-market"

    async def _get_symbol_data(self, symbol):
        """Get current data for a specific symbol"""
        market_data = await self._fetch_market_data()
        return market_data.get(symbol, {'price': 1.1700, 'change': 0})

    async def _calculate_atr(self, symbol):
        """Calculate Average True Range for volatility"""
        # Simulated ATR calculation
        base_atr = {
            'EURUSD': random.uniform(0.0012, 0.0018),
            'GBPUSD': random.uniform(0.0015, 0.0025),
            'USDJPY': random.uniform(0.08, 0.15),
            'USDCHF': random.uniform(0.0010, 0.0015),
            'AUDUSD': random.uniform(0.0014, 0.0022),
            'USDCAD': random.uniform(0.0012, 0.0020)
        }
        return base_atr.get(symbol, random.uniform(0.0012, 0.0020))

    def _get_pip_value(self, symbol, account_balance):
        """Calculate pip value for position sizing"""
        if 'JPY' in symbol:
            return 0.01  # For JPY pairs
        else:
            return 0.10  # For major pairs

    async def _fetch_forex_news(self):
        """Fetch forex news"""
        try:
            # Simulated news data
            current_time = datetime.utcnow()
            news_items = [
                {
                    'time': current_time + timedelta(hours=1),
                    'currency': 'USD',
                    'event': 'Non-Farm Payrolls',
                    'impact': 'high',
                    'forecast': '200K'
                },
                {
                    'time': current_time + timedelta(hours=2),
                    'currency': 'EUR',
                    'event': 'ECB Interest Rate Decision',
                    'impact': 'high',
                    'forecast': '0.00%'
                },
                {
                    'time': current_time + timedelta(hours=3),
                    'currency': 'GBP',
                    'event': 'GDP Growth Rate',
                    'impact': 'medium',
                    'forecast': '0.2%'
                },
                {
                    'time': current_time + timedelta(hours=4),
                    'currency': 'JPY',
                    'event': 'Bank of Japan Meeting',
                    'impact': 'high',
                    'forecast': '-0.10%'
                },
                {
                    'time': current_time + timedelta(hours=5),
                    'currency': 'CAD',
                    'event': 'Employment Change',
                    'impact': 'medium',
                    'forecast': '15K'
                },
                {
                    'time': current_time + timedelta(hours=6),
                    'currency': 'AUD',
                    'event': 'RBA Cash Rate',
                    'impact': 'high',
                    'forecast': '4.35%'
                }
            ]
            return news_items
            
        except Exception as e:
            logger.error(f"Error fetching news: {e}")
            return []

    def _get_impact_emoji(self, impact):
        """Get emoji for news impact level"""
        return {
            'high': '🔴',
            'medium': '🟡', 
            'low': '🟢'
        }.get(impact, '⚪')

    def _convert_to_tradingview_symbol(self, symbol):
        """Convert MT5 symbol to TradingView format"""
        return symbol  # Most symbols are the same

    async def _get_symbol_analysis(self, symbol):
        """Get technical analysis for a symbol"""
        try:
            market_data = await self._get_symbol_data(symbol)
            price = market_data['price']
            
            # Simulated technical analysis
            rsi = 50 + random.uniform(-25, 25)
            rsi_signal = "Oversold" if rsi < 30 else "Overbought" if rsi > 70 else "Neutral"
            
            macd_signal = random.choice(["Bullish", "Bearish", "Neutral"])
            trend = "Uptrend" if market_data['change'] > 0.2 else "Downtrend" if market_data['change'] < -0.2 else "Sideways"
            
            support = price * random.uniform(0.995, 0.999)
            resistance = price * random.uniform(1.001, 1.005)
            
            if rsi < 30 and macd_signal == "Bullish":
                recommendation = "Strong Buy signal - Oversold with bullish momentum"
            elif rsi > 70 and macd_signal == "Bearish":
                recommendation = "Strong Sell signal - Overbought with bearish momentum"
            else:
                recommendation = "Wait for clearer signal or trade the range"
            
            return {
                'price': price,
                'trend': trend,
                'rsi': rsi,
                'rsi_signal': rsi_signal,
                'macd_signal': macd_signal,
                'support': support,
                'resistance': resistance,
                'recommendation': recommendation
            }
            
        except Exception as e:
            logger.error(f"Error in symbol analysis: {e}")
            return {
                'price': 1.1700,
                'trend': 'Unknown',
                'rsi': 50,
                'rsi_signal': 'Neutral',
                'macd_signal': 'Neutral',
                'support': 1.1680,
                'resistance': 1.1720,
                'recommendation': 'Analysis unavailable'
            }

    async def handle_callback_query(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Handle button callbacks"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        # Send response directly to the callback query
        if data == 'market_status':
            await self._handle_callback_market_status(query, context)
        elif data == 'best_market':
            await self._handle_callback_best_market(query, context)
        elif data == 'lot_size':
            await self._handle_callback_lot_size(query, context)
        elif data == 'news':
            await self._handle_callback_news(query, context)
        elif data == 'chart':
            await self._handle_callback_chart(query, context)
        elif data.startswith('chart_'):
            symbol = data.split('_')[1]
            await self._handle_callback_chart_symbol(query, context, symbol)
        elif data.startswith('lot_'):
            symbol = data.split('_')[1]
            await self._handle_callback_lot_symbol(query, context, symbol)
        elif data.startswith('sl_'):
            symbol = data.split('_')[1]
            await self._handle_callback_sl_symbol(query, context, symbol)
        elif data.startswith('tp_'):
            symbol = data.split('_')[1]
            await self._handle_callback_tp_symbol(query, context, symbol)

    async def _handle_callback_market_status(self, query, context):
        """Handle market status callback"""
        try:
            utc_now = datetime.utcnow()
            current_hour = utc_now.hour
            
            status_msg = f"🌍 **Global Forex Market Status**\n⏰ Current UTC Time: {utc_now.strftime('%H:%M')}\n\n"
            
            for session, times in self.market_sessions.items():
                is_open = self._is_session_open(current_hour, times['open'], times['close'])
                status_icon = "🟢 OPEN" if is_open else "🔴 CLOSED"
                
                if is_open:
                    next_event = f"Closes at {times['close']:02d}:00 UTC"
                else:
                    next_event = f"Opens at {times['open']:02d}:00 UTC"
                
                status_msg += f"**{session.upper()}**: {status_icon}\n└ {next_event}\n\n"
            
            overlaps = self._get_market_overlaps(current_hour)
            if overlaps:
                status_msg += f"🔥 **Active Overlaps**: {', '.join(overlaps)}\n"
                status_msg += "💡 *Higher volatility expected during overlaps*\n\n"
            
            status_msg += "⭐ **Best Trading Hours (UTC)**:\n"
            status_msg += "• 08:00-12:00 (London Morning)\n"
            status_msg += "• 13:00-17:00 (London-NY Overlap)\n"
            status_msg += "• 01:00-04:00 (Tokyo-Sydney Overlap)"
            
            await query.edit_message_text(status_msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in market status callback: {e}")
            await query.edit_message_text("❌ Error fetching market status. Please try again.")

    async def _handle_callback_best_market(self, query, context):
        """Handle best market callback"""
        try:
            await query.edit_message_text("🔍 Analyzing market conditions... Please wait.")
            
            market_data = await self._fetch_market_data()
            if not market_data:
                await query.edit_message_text("❌ Unable to fetch market data. Please try again.")
                return
            
            best_pair = await self._analyze_best_market(market_data)
            if not best_pair:
                await query.edit_message_text("❌ No clear trend detected. Market may be ranging.")
                return
            
            msg = f"""
🎯 **BEST MARKET OPPORTUNITY**

**Pair**: {best_pair['symbol']}
**Current Price**: {best_pair['price']:.5f}
**24h Change**: {best_pair['change']:+.2f}%
**Trend**: {best_pair['trend']} ({best_pair['strength']})

💡 **AI Analysis**:
{best_pair['analysis']}

**Recommended Action**: {best_pair['recommendation']}
**Entry**: {best_pair['entry']:.5f}
**Stop Loss**: {best_pair['sl']:.5f}
**Take Profit**: {best_pair['tp']:.5f}

**Risk-Reward**: 1:{best_pair['rr_ratio']:.1f}
**Market Session**: {best_pair['session']}

Use /lot_size for position calculation!
            """
            
            keyboard = [
                [InlineKeyboardButton("💰 Calculate Lot Size", callback_data=f'lot_{best_pair["symbol"]}')],
                [InlineKeyboardButton("🔄 Refresh Analysis", callback_data='best_market')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in best market callback: {e}")
            await query.edit_message_text("❌ Error analyzing markets. Please try again.")

    async def _handle_callback_lot_size(self, query, context):
        """Handle lot size callback"""
        await self._handle_callback_lot_symbol(query, context, 'EURUSD')

    async def _handle_callback_lot_symbol(self, query, context, symbol):
        """Handle lot size callback for specific symbol"""
        try:
            account_balance = 10000
            risk_percent = RISK_MANAGEMENT['risk_percent_per_trade']
            
            market_data = await self._get_symbol_data(symbol)
            if not market_data:
                await query.edit_message_text(f"❌ Unable to fetch data for {symbol}")
                return
            
            atr = await self._calculate_atr(symbol)
            suggested_sl_pips = max(atr * 10000, 20)
            
            risk_amount = account_balance * (risk_percent / 100)
            pip_value = self._get_pip_value(symbol, account_balance)
            lot_size = round(risk_amount / (suggested_sl_pips * pip_value), 2)
            
            max_lot = TRADING_CONFIG['max_lot_size']
            min_lot = TRADING_CONFIG['min_lot_size']
            lot_size = max(min_lot, min(lot_size, max_lot))
            
            msg = f"""
💰 **POSITION SIZE CALCULATOR**

**Symbol**: {symbol}
**Current Price**: {market_data['price']:.5f}
**Account Balance**: ${account_balance:,.2f}

📊 **Risk Management**:
**Risk per Trade**: {risk_percent}% (${risk_amount:.2f})
**Suggested SL**: {suggested_sl_pips:.0f} pips
**Pip Value**: ${pip_value:.2f}

🎯 **RECOMMENDED LOT SIZE**: **{lot_size}**

**Max Risk**: ${lot_size * suggested_sl_pips * pip_value:.2f}
**Margin Required**: ${lot_size * market_data['price'] * 1000:.2f}

Ready to trade? Check /chart {symbol} first!
            """
            
            await query.edit_message_text(msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in lot size callback: {e}")
            await query.edit_message_text("❌ Error calculating lot size. Please try again.")

    async def _handle_callback_news(self, query, context):
        """Handle news callback"""
        try:
            await query.edit_message_text("📰 Fetching latest forex news...")
            
            news_data = await self._fetch_forex_news()
            
            news_msg = "📰 **LATEST FOREX NEWS & EVENTS**\n\n"
            
            for item in news_data[:6]:
                impact_emoji = self._get_impact_emoji(item['impact'])
                time_str = item['time'].strftime('%H:%M')
                
                news_msg += f"{impact_emoji} **{time_str}** - {item['currency']}\n"
                news_msg += f"└ {item['event']}\n"
                if item.get('forecast'):
                    news_msg += f"└ Forecast: {item['forecast']}\n"
                news_msg += "\n"
            
            high_impact = [item for item in news_data if item['impact'] == 'high']
            if high_impact:
                news_msg += f"⚠️ **{len(high_impact)} HIGH-IMPACT events today**\n"
                news_msg += "💡 *Consider reducing position sizes*\n\n"
            
            news_msg += "🔗 Full calendar: forexfactory.com/calendar"
            
            await query.edit_message_text(news_msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in news callback: {e}")
            await query.edit_message_text("❌ Error fetching news. Please try again.")

    async def _handle_callback_chart(self, query, context):
        """Handle chart callback"""
        await self._handle_callback_chart_symbol(query, context, 'EURUSD')

    async def _handle_callback_chart_symbol(self, query, context, symbol):
        """Handle chart callback for specific symbol"""
        try:
            tv_symbol = self._convert_to_tradingview_symbol(symbol)
            chart_url = f"https://www.tradingview.com/chart/?symbol=FX%3A{tv_symbol}"
            
            analysis = await self._get_symbol_analysis(symbol)
            
            msg = f"""
📈 **CHART ANALYSIS - {symbol}**

**Current Price**: {analysis['price']:.5f}
**Trend**: {analysis['trend']}
**RSI (14)**: {analysis['rsi']:.1f} ({analysis['rsi_signal']})
**MACD**: {analysis['macd_signal']}

**Support**: {analysis['support']:.5f}
**Resistance**: {analysis['resistance']:.5f}

💡 **Analysis**: {analysis['recommendation']}

Use /lot_size {symbol} to calculate position size!
            """
            
            keyboard = [
                [InlineKeyboardButton("📊 Open Chart", url=chart_url)],
                [InlineKeyboardButton("💰 Calculate Position", callback_data=f'lot_{symbol}')]
            ]
            reply_markup = InlineKeyboardMarkup(keyboard)
            
            await query.edit_message_text(msg, reply_markup=reply_markup, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in chart callback: {e}")
            await query.edit_message_text("❌ Error generating chart. Please try again.")

    async def _handle_callback_sl_symbol(self, query, context, symbol):
        """Handle stop loss callback for specific symbol"""
        try:
            market_data = await self._get_symbol_data(symbol)
            atr = await self._calculate_atr(symbol)
            current_price = market_data['price']
            
            conservative_sl = atr * 1.5
            moderate_sl = atr * 2.0
            aggressive_sl = atr * 2.5
            
            msg = f"""
🛡️ **STOP LOSS SUGGESTIONS - {symbol}**

**Current Price**: {current_price:.5f}
**ATR (14)**: {atr:.5f} ({atr*10000:.1f} pips)

📊 **Stop Loss Levels**:

**Conservative** (1.5 ATR):
• Long: {current_price - conservative_sl:.5f} ({conservative_sl*10000:.0f} pips)
• Short: {current_price + conservative_sl:.5f} ({conservative_sl*10000:.0f} pips)

**Moderate** (2.0 ATR):
• Long: {current_price - moderate_sl:.5f} ({moderate_sl*10000:.0f} pips)
• Short: {current_price + moderate_sl:.5f} ({moderate_sl*10000:.0f} pips)

💡 **Recommendation**: Use **Moderate** (2.0 ATR)

Use /take_profit {symbol} for profit targets!
            """
            
            await query.edit_message_text(msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in stop loss callback: {e}")
            await query.edit_message_text("❌ Error calculating stop loss. Please try again.")

    async def _handle_callback_tp_symbol(self, query, context, symbol):
        """Handle take profit callback for specific symbol"""
        try:
            market_data = await self._get_symbol_data(symbol)
            atr = await self._calculate_atr(symbol)
            current_price = market_data['price']
            stop_loss = atr * 2.0
            
            msg = f"""
🎯 **TAKE PROFIT SUGGESTIONS - {symbol}**

**Current Price**: {current_price:.5f}
**Recommended SL**: {atr*2*10000:.0f} pips

📊 **Take Profit Levels**:

**Risk:Reward 1:1.5**
• Long TP: {current_price + (stop_loss * 1.5):.5f}
• Short TP: {current_price - (stop_loss * 1.5):.5f}

**Risk:Reward 1:2**
• Long TP: {current_price + (stop_loss * 2):.5f}
• Short TP: {current_price - (stop_loss * 2):.5f}

**Risk:Reward 1:2.5**
• Long TP: {current_price + (stop_loss * 2.5):.5f}
• Short TP: {current_price - (stop_loss * 2.5):.5f}

💡 **Recommendation**: Use 1:2 ratio for day trading

Use /chart {symbol} to analyze entry!
            """
            
            await query.edit_message_text(msg, parse_mode='Markdown')
            
        except Exception as e:
            logger.error(f"Error in take profit callback: {e}")
            await query.edit_message_text("❌ Error calculating take profit. Please try again.")

def main():
    """Main function to run the enhanced Telegram bot"""
    try:
        # Create bot instance
        bot = EnhancedTradingBot()
        
        # Create application
        application = Application.builder().token(bot.bot_token).build()
        
        # Add command handlers
        application.add_handler(CommandHandler("start", bot.start_command))
        application.add_handler(CommandHandler("market_status", bot.market_status_command))
        application.add_handler(CommandHandler("marketstatus", bot.market_status_command))  # Alternative
        application.add_handler(CommandHandler("best_market", bot.best_market_command))
        application.add_handler(CommandHandler("bestmarket", bot.best_market_command))  # Alternative
        application.add_handler(CommandHandler("lot_size", bot.lot_size_command))
        application.add_handler(CommandHandler("lotsize", bot.lot_size_command))  # Alternative
        application.add_handler(CommandHandler("risk", bot.risk_command))
        application.add_handler(CommandHandler("stop_loss", bot.stop_loss_command))
        application.add_handler(CommandHandler("stoploss", bot.stop_loss_command))  # Alternative
        application.add_handler(CommandHandler("take_profit", bot.take_profit_command))
        application.add_handler(CommandHandler("takeprofit", bot.take_profit_command))  # Alternative
        application.add_handler(CommandHandler("news", bot.news_command))
        application.add_handler(CommandHandler("chart", bot.chart_command))
        
        # Add callback query handler
        application.add_handler(CallbackQueryHandler(bot.handle_callback_query))
        
        print("🤖 Enhanced Telegram Trading Bot Started!")
        print(f"📱 Bot Token: {bot.bot_token[:20]}...")
        print(f"💬 Chat ID: {bot.chat_id}")
        print("🚀 Ready to receive commands!")
        print("\n📋 Available Commands:")
        print("• /start - Show main menu")
        print("• /market_status - Check market sessions") 
        print("• /best_market - Find best trading opportunity")
        print("• /lot_size [SYMBOL] - Calculate position size")
        print("• /risk [SYMBOL] - Analyze trade risk")
        print("• /stop_loss [SYMBOL] - Suggest stop loss levels")
        print("• /take_profit [SYMBOL] - Suggest take profit targets")
        print("• /news - Latest forex news")
        print("• /chart [SYMBOL] - TradingView chart analysis")
        
        # Run the bot
        application.run_polling(drop_pending_updates=True)
        
    except Exception as e:
        logger.error(f"Error starting bot: {e}")
        print(f"❌ Error starting bot: {e}")

if __name__ == "__main__":
    main()
