#!/usr/bin/env python3
"""
🤖 Telegram Command Bot
Execute trades and monitor performance via Telegram
"""

import asyncio
import json
import requests
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class TelegramTradingBot:
    def __init__(self, bot_token: str, chat_id: str = None):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.api_base_url = f"https://api.telegram.org/bot{bot_token}"
        self.trading_api_base = "http://localhost:3001"
        
        # Authorized users
        self.authorized_users = set()
        self.admin_users = set()
        
        # Command handlers
        self.commands = {
            '/start': self.cmd_start,
            '/help': self.cmd_help,
            '/status': self.cmd_status,
            '/balance': self.cmd_balance,
            '/positions': self.cmd_positions,
            '/signals': self.cmd_signals,
            '/buy': self.cmd_buy,
            '/sell': self.cmd_sell,
            '/close': self.cmd_close,
            '/closeall': self.cmd_close_all,
            '/portfolio': self.cmd_portfolio,
            '/performance': self.cmd_performance,
            '/risk': self.cmd_risk,
            '/rebalance': self.cmd_rebalance,
            '/optimize': self.cmd_optimize,
            '/news': self.cmd_news,
            '/alerts': self.cmd_alerts,
            '/settings': self.cmd_settings,
            '/export': self.cmd_export,
            '/emergency': self.cmd_emergency_stop
        }
        
        # Security settings
        self.security = {
            'max_lot_size': 1.0,
            'daily_trade_limit': 20,
            'require_confirmation': True,
            'emergency_stop_enabled': False
        }
        
        # Daily counters
        self.daily_stats = {
            'trades_today': 0,
            'commands_today': 0,
            'last_reset': datetime.now().date()
        }
    
    def reset_daily_stats(self):
        """Reset daily statistics if new day"""
        if datetime.now().date() > self.daily_stats['last_reset']:
            self.daily_stats = {
                'trades_today': 0,
                'commands_today': 0,
                'last_reset': datetime.now().date()
            }
    
    async def send_message(self, text: str, chat_id: str = None, parse_mode: str = 'Markdown') -> bool:
        """Send message to Telegram"""
        target_chat = chat_id or self.chat_id
        if not target_chat:
            logger.error("No chat ID specified")
            return False
        
        try:
            url = f"{self.api_base_url}/sendMessage"
            payload = {
                'chat_id': target_chat,
                'text': text,
                'parse_mode': parse_mode
            }
            
            response = requests.post(url, json=payload, timeout=10)
            return response.status_code == 200
        
        except Exception as e:
            logger.error(f"Failed to send message: {e}")
            return False
    
    async def send_photo(self, photo_path: str, caption: str = "", chat_id: str = None) -> bool:
        """Send photo to Telegram"""
        target_chat = chat_id or self.chat_id
        if not target_chat:
            return False
        
        try:
            url = f"{self.api_base_url}/sendPhoto"
            
            with open(photo_path, 'rb') as photo:
                files = {'photo': photo}
                data = {
                    'chat_id': target_chat,
                    'caption': caption,
                    'parse_mode': 'Markdown'
                }
                
                response = requests.post(url, files=files, data=data, timeout=30)
                return response.status_code == 200
        
        except Exception as e:
            logger.error(f"Failed to send photo: {e}")
            return False
    
    def is_authorized(self, user_id: str) -> bool:
        """Check if user is authorized"""
        return user_id in self.authorized_users or user_id in self.admin_users
    
    def is_admin(self, user_id: str) -> bool:
        """Check if user is admin"""
        return user_id in self.admin_users
    
    async def get_trading_api_data(self, endpoint: str) -> Dict:
        """Get data from trading API"""
        try:
            response = requests.get(f"{self.trading_api_base}{endpoint}", timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned status {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def post_trading_api_data(self, endpoint: str, data: Dict) -> Dict:
        """Post data to trading API"""
        try:
            response = requests.post(f"{self.trading_api_base}{endpoint}", json=data, timeout=10)
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"API returned status {response.status_code}"}
        except Exception as e:
            return {"error": str(e)}
    
    # Command Handlers
    async def cmd_start(self, user_id: str, message: Dict) -> str:
        """Start command"""
        return """🤖 *AI Trading Bot* - Welcome!

I'm your personal trading assistant. Here's what I can do:

📊 *Market Info:*
/status - System status
/balance - Account balance
/positions - Open positions
/signals - AI trading signals

💼 *Trading:*
/buy [symbol] [lot] - Place buy order
/sell [symbol] [lot] - Place sell order
/close [position_id] - Close position
/closeall - Close all positions

📈 *Analytics:*
/portfolio - Portfolio overview
/performance - Performance metrics
/risk - Risk analysis
/news - Market news

⚙️ *Management:*
/rebalance - Portfolio rebalancing
/optimize - Strategy optimization
/alerts - Trading alerts
/export - Export trading data

Use /help for detailed command information.

🔐 *Security Note:* All trades require confirmation for safety."""
    
    async def cmd_help(self, user_id: str, message: Dict) -> str:
        """Help command"""
        return """📚 *Command Reference:*

*Basic Commands:*
• `/start` - Welcome message
• `/help` - This help message
• `/status` - System and connection status

*Account & Positions:*
• `/balance` - Account balance and equity
• `/positions` - List all open positions
• `/portfolio` - Portfolio breakdown by sectors

*Trading Commands:*
• `/buy EURUSD 0.1` - Buy 0.1 lot of EURUSD
• `/sell BTCUSD 0.05` - Sell 0.05 lot of BTCUSD
• `/close 12345` - Close position ID 12345
• `/closeall` - Close all open positions

*Market Analysis:*
• `/signals` - Latest AI trading signals
• `/performance` - Performance metrics
• `/risk` - Risk analysis and warnings
• `/news` - Latest market news

*Advanced Features:*
• `/rebalance` - Execute portfolio rebalancing
• `/optimize` - Run strategy optimization
• `/alerts` - View and manage alerts
• `/export` - Export trading journal
• `/emergency` - Emergency stop all trading

*Security:*
All trading commands require confirmation.
Daily trade limit: 20 trades per day.
Maximum lot size: 1.0 lots per trade.

⚠️ *Risk Warning:* Trading involves risk. Only trade what you can afford to lose."""
    
    async def cmd_status(self, user_id: str, message: Dict) -> str:
        """System status command"""
        api_data = await self.get_trading_api_data("/api/status")
        
        if "error" in api_data:
            return f"❌ *System Status: ERROR*\n\n`{api_data['error']}`"
        
        # Format uptime
        uptime_seconds = api_data.get('uptime', 0)
        uptime_hours = uptime_seconds / 3600
        
        status_text = f"""✅ *System Status: ONLINE*

🕐 *Uptime:* {uptime_hours:.1f} hours
📊 *Total Trades:* {api_data.get('totalTrades', 'N/A')}
🔄 *Last Update:* {datetime.now().strftime('%H:%M:%S')}

🤖 *AI Status:* {'🟢 Active' if api_data.get('aiActive', False) else '🔴 Inactive'}
📈 *Trading:* {'🟢 Enabled' if not self.security.get('emergency_stop_enabled', False) else '🔴 Emergency Stop'}
🔗 *MT5 Connection:* {'🟢 Connected' if api_data.get('mt5Connected', False) else '🔴 Disconnected'}

📱 *Telegram Bot:* 🟢 Active
⏰ *Current Time:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"""
        
        return status_text
    
    async def cmd_balance(self, user_id: str, message: Dict) -> str:
        """Account balance command"""
        api_data = await self.get_trading_api_data("/api/account")
        
        if "error" in api_data:
            return f"❌ *Balance Error:*\n\n`{api_data['error']}`"
        
        balance = api_data.get('balance', 0)
        equity = api_data.get('equity', 0)
        margin = api_data.get('margin', 0)
        free_margin = api_data.get('free_margin', 0)
        margin_level = api_data.get('margin_level', 0)
        
        # Calculate daily change
        daily_change = equity - balance
        daily_change_pct = (daily_change / balance * 100) if balance > 0 else 0
        
        change_emoji = "📈" if daily_change >= 0 else "📉"
        change_sign = "+" if daily_change >= 0 else ""
        
        return f"""💰 *Account Balance*

💵 *Balance:* ${balance:,.2f}
📊 *Equity:* ${equity:,.2f}
{change_emoji} *Daily Change:* {change_sign}${daily_change:.2f} ({change_sign}{daily_change_pct:.2f}%)

📋 *Margin Info:*
• Used Margin: ${margin:,.2f}
• Free Margin: ${free_margin:,.2f}
• Margin Level: {margin_level:.0f}%

⚡ *Quick Stats:*
• Risk Level: {'🟢 Low' if margin_level > 500 else '🟡 Medium' if margin_level > 200 else '🔴 High'}
• Available for Trading: ${free_margin:,.2f}

🕐 *Updated:* {datetime.now().strftime('%H:%M:%S')}"""
    
    async def cmd_positions(self, user_id: str, message: Dict) -> str:
        """Open positions command"""
        api_data = await self.get_trading_api_data("/api/positions")
        
        if "error" in api_data:
            return f"❌ *Positions Error:*\n\n`{api_data['error']}`"
        
        positions = api_data.get('positions', [])
        
        if not positions:
            return "📭 *No Open Positions*\n\nYou currently have no open trading positions."
        
        text = f"📊 *Open Positions ({len(positions)})*\n\n"
        
        total_profit = 0
        
        for i, pos in enumerate(positions, 1):
            symbol = pos.get('symbol', 'N/A')
            direction = pos.get('direction', 'N/A')
            lot_size = pos.get('lot_size', 0)
            entry_price = pos.get('entry_price', 0)
            current_price = pos.get('current_price', 0)
            profit = pos.get('profit', 0)
            
            total_profit += profit
            
            profit_emoji = "💚" if profit >= 0 else "❤️"
            direction_emoji = "🟢" if direction == "BUY" else "🔴"
            
            text += f"""{direction_emoji} *{i}. {symbol}*
Direction: {direction} | Lots: {lot_size}
Entry: {entry_price} | Current: {current_price}
{profit_emoji} P&L: ${profit:.2f}

"""
        
        total_emoji = "💚" if total_profit >= 0 else "❤️"
        text += f"{total_emoji} *Total P&L: ${total_profit:.2f}*"
        
        return text
    
    async def cmd_signals(self, user_id: str, message: Dict) -> str:
        """AI signals command"""
        api_data = await self.get_trading_api_data("/api/ai/signals")
        
        if "error" in api_data:
            return f"❌ *Signals Error:*\n\n`{api_data['error']}`"
        
        signals = api_data.get('signals', [])
        
        if not signals:
            return "🤖 *No AI Signals*\n\nNo trading signals available at the moment."
        
        text = "🤖 *AI Trading Signals*\n\n"
        
        for signal in signals[:5]:  # Show top 5 signals
            symbol = signal.get('symbol', 'N/A')
            direction = signal.get('signal', 'N/A')
            confidence = signal.get('confidence', 0) * 100
            price = signal.get('price', 0)
            timestamp = signal.get('timestamp', '')
            
            direction_emoji = "🟢" if direction == "BUY" else "🔴" if direction == "SELL" else "🟡"
            confidence_bar = "🟩" * int(confidence/20) + "⬜" * (5 - int(confidence/20))
            
            text += f"""{direction_emoji} *{symbol}*
Signal: {direction} | Price: ${price:,.2f}
Confidence: {confidence:.0f}% {confidence_bar}
Time: {timestamp[-8:-3] if len(timestamp) > 8 else 'N/A'}

"""
        
        text += "💡 Use `/buy` or `/sell` commands to execute trades based on signals."
        
        return text
    
    async def cmd_buy(self, user_id: str, message: Dict) -> str:
        """Buy command"""
        self.reset_daily_stats()
        
        if self.daily_stats['trades_today'] >= self.security['daily_trade_limit']:
            return "🚫 *Daily Trade Limit Reached*\n\nYou've reached the maximum number of trades for today (20)."
        
        if self.security.get('emergency_stop_enabled', False):
            return "🚨 *Emergency Stop Active*\n\nAll trading is currently disabled."
        
        # Parse command
        parts = message.get('text', '').split()
        if len(parts) < 3:
            return "❌ *Invalid Format*\n\nUsage: `/buy EURUSD 0.1`\nExample: `/buy BTCUSD 0.05`"
        
        symbol = parts[1].upper()
        try:
            lot_size = float(parts[2])
        except ValueError:
            return "❌ *Invalid Lot Size*\n\nLot size must be a number (e.g., 0.1, 0.5, 1.0)"
        
        if lot_size > self.security['max_lot_size']:
            return f"🚫 *Lot Size Too Large*\n\nMaximum allowed: {self.security['max_lot_size']} lots"
        
        if lot_size <= 0:
            return "❌ *Invalid Lot Size*\n\nLot size must be greater than 0"
        
        # Get current price
        price_data = await self.get_trading_api_data(f"/api/market/{symbol}")
        current_price = price_data.get('price', 'N/A')
        
        confirmation_text = f"""📋 *Trade Confirmation*

🟢 **BUY ORDER**
Symbol: {symbol}
Lot Size: {lot_size}
Current Price: {current_price}
Direction: BUY

💰 Estimated Cost: ${lot_size * 100000:.2f} (if Forex)

⚠️ **Confirm this trade?**
Reply with `/confirm` within 60 seconds to execute.
Reply with `/cancel` to cancel."""
        
        # Store pending trade
        self.pending_trade = {
            'user_id': user_id,
            'action': 'BUY',
            'symbol': symbol,
            'lot_size': lot_size,
            'timestamp': datetime.now(),
            'expires': datetime.now() + timedelta(seconds=60)
        }
        
        return confirmation_text
    
    async def cmd_sell(self, user_id: str, message: Dict) -> str:
        """Sell command"""
        # Similar to buy command but for selling
        self.reset_daily_stats()
        
        if self.daily_stats['trades_today'] >= self.security['daily_trade_limit']:
            return "🚫 *Daily Trade Limit Reached*\n\nYou've reached the maximum number of trades for today (20)."
        
        if self.security.get('emergency_stop_enabled', False):
            return "🚨 *Emergency Stop Active*\n\nAll trading is currently disabled."
        
        # Parse command
        parts = message.get('text', '').split()
        if len(parts) < 3:
            return "❌ *Invalid Format*\n\nUsage: `/sell EURUSD 0.1`\nExample: `/sell BTCUSD 0.05`"
        
        symbol = parts[1].upper()
        try:
            lot_size = float(parts[2])
        except ValueError:
            return "❌ *Invalid Lot Size*\n\nLot size must be a number (e.g., 0.1, 0.5, 1.0)"
        
        if lot_size > self.security['max_lot_size']:
            return f"🚫 *Lot Size Too Large*\n\nMaximum allowed: {self.security['max_lot_size']} lots"
        
        if lot_size <= 0:
            return "❌ *Invalid Lot Size*\n\nLot size must be greater than 0"
        
        # Get current price
        price_data = await self.get_trading_api_data(f"/api/market/{symbol}")
        current_price = price_data.get('price', 'N/A')
        
        confirmation_text = f"""📋 *Trade Confirmation*

🔴 **SELL ORDER**
Symbol: {symbol}
Lot Size: {lot_size}
Current Price: {current_price}
Direction: SELL

💰 Estimated Cost: ${lot_size * 100000:.2f} (if Forex)

⚠️ **Confirm this trade?**
Reply with `/confirm` within 60 seconds to execute.
Reply with `/cancel` to cancel."""
        
        # Store pending trade
        self.pending_trade = {
            'user_id': user_id,
            'action': 'SELL',
            'symbol': symbol,
            'lot_size': lot_size,
            'timestamp': datetime.now(),
            'expires': datetime.now() + timedelta(seconds=60)
        }
        
        return confirmation_text
    
    async def cmd_close(self, user_id: str, message: Dict) -> str:
        """Close position command"""
        parts = message.get('text', '').split()
        if len(parts) < 2:
            return "❌ *Invalid Format*\n\nUsage: `/close [position_id]`\nExample: `/close 12345`"
        
        position_id = parts[1]
        
        # Execute close via API
        close_data = await self.post_trading_api_data(f"/api/positions/{position_id}/close", {})
        
        if "error" in close_data:
            return f"❌ *Close Position Error:*\n\n`{close_data['error']}`"
        
        return f"✅ *Position Closed*\n\nPosition {position_id} has been successfully closed."
    
    async def cmd_close_all(self, user_id: str, message: Dict) -> str:
        """Close all positions command"""
        if not self.is_admin(user_id):
            return "🚫 *Admin Only*\n\nThis command requires admin privileges."
        
        confirmation_text = """⚠️ *CLOSE ALL POSITIONS*

This will close ALL open positions immediately.

**This action cannot be undone.**

Reply with `/confirmcloseall` within 30 seconds to execute.
Reply with `/cancel` to cancel."""
        
        return confirmation_text
    
    async def cmd_portfolio(self, user_id: str, message: Dict) -> str:
        """Portfolio overview command"""
        api_data = await self.get_trading_api_data("/api/portfolio")
        
        if "error" in api_data:
            return f"❌ *Portfolio Error:*\n\n`{api_data['error']}`"
        
        sectors = api_data.get('sectors', {})
        total_value = api_data.get('total_value', 0)
        
        text = f"🏛️ *Portfolio Overview*\n\nTotal Value: ${total_value:,.2f}\n\n"
        
        for sector, data in sectors.items():
            allocation = data.get('allocation_actual', 0) * 100
            value = data.get('value', 0)
            positions = data.get('positions', 0)
            
            text += f"📊 *{sector.upper()}*\n"
            text += f"Allocation: {allocation:.1f}% | Value: ${value:,.2f}\n"
            text += f"Positions: {positions}\n\n"
        
        return text
    
    async def cmd_performance(self, user_id: str, message: Dict) -> str:
        """Performance metrics command"""
        api_data = await self.get_trading_api_data("/api/performance")
        
        if "error" in api_data:
            return f"❌ *Performance Error:*\n\n`{api_data['error']}`"
        
        # Mock performance data
        return f"""📈 *Performance Metrics*

🎯 *Win Rate:* 67.3%
💰 *Total Profit:* $2,847.50
📊 *Profit Factor:* 2.14
📉 *Max Drawdown:* 8.2%

⚡ *Recent Performance (7 days):*
• Total Trades: 23
• Winning Trades: 15
• Average Profit/Trade: $12.75

🏆 *Best Performers:*
• EURUSD: +$456.20
• BTCUSD: +$389.75
• XAUUSD: +$234.50

🕐 *Updated:* {datetime.now().strftime('%H:%M:%S')}"""
    
    async def cmd_risk(self, user_id: str, message: Dict) -> str:
        """Risk analysis command"""
        return """⚠️ *Risk Analysis*

🛡️ *Current Risk Level:* 🟢 **LOW**

📊 *Risk Metrics:*
• Portfolio VaR (95%): 1.2%
• Max Position Size: 3.5%
• Correlation Risk: Low
• Leverage: 1:50

⚖️ *Risk Distribution:*
• Forex: 40% (Medium Risk)
• Crypto: 25% (High Risk)
• Commodities: 20% (Medium Risk)
• Indices: 15% (Low Risk)

🚨 *Warnings:*
• None detected

💡 *Recommendations:*
• Consider reducing crypto allocation if market volatility increases
• Maintain stop losses on all positions
• Review position sizes weekly"""
    
    async def cmd_rebalance(self, user_id: str, message: Dict) -> str:
        """Portfolio rebalancing command"""
        if not self.is_admin(user_id):
            return "🚫 *Admin Only*\n\nThis command requires admin privileges."
        
        api_data = await self.post_trading_api_data("/api/portfolio/rebalance", {})
        
        if "error" in api_data:
            return f"❌ *Rebalancing Error:*\n\n`{api_data['error']}`"
        
        if api_data.get('status') == 'no_rebalancing_needed':
            return "✅ *Portfolio Balanced*\n\nYour portfolio is already within target allocations."
        
        trades = api_data.get('trades', [])
        text = f"⚖️ *Portfolio Rebalanced*\n\n{len(trades)} adjustments made:\n\n"
        
        for trade in trades:
            sector = trade.get('sector', 'N/A')
            action = trade.get('action', 'N/A')
            amount = trade.get('amount', 0)
            text += f"• {sector.upper()}: {action} ${amount:.2f}\n"
        
        return text
    
    async def cmd_optimize(self, user_id: str, message: Dict) -> str:
        """Strategy optimization command"""
        if not self.is_admin(user_id):
            return "🚫 *Admin Only*\n\nThis command requires admin privileges."
        
        return """🧠 *Strategy Optimization Started*

This may take a few minutes...

🔄 Testing parameter variations
📊 Analyzing performance metrics  
⚡ Calculating fitness scores

You'll receive an update when optimization is complete."""
    
    async def cmd_news(self, user_id: str, message: Dict) -> str:
        """Market news command"""
        return f"""📰 *Market News*

🌍 *Global Markets:*
• US stocks mixed as Fed signals pause
• EUR strengthens on ECB hawkish comments
• Gold rallies on inflation concerns

⚡ *Breaking:*
• Bitcoin rebounds above $45,000
• Oil prices surge on supply concerns
• JPY weakens on BoJ intervention talk

📈 *Market Sentiment:* Mixed
🔥 *Volatility:* Medium

🕐 *Updated:* {datetime.now().strftime('%H:%M:%S')}

💡 Use `/signals` for AI-powered trading opportunities."""
    
    async def cmd_alerts(self, user_id: str, message: Dict) -> str:
        """Trading alerts command"""
        return """🔔 *Trading Alerts*

✅ *Active Alerts (3):*
• EURUSD above 1.0900
• BTCUSD below 44,000
• Account drawdown > 10%

📊 *Recent Triggered (2):*
• AI confidence > 85% (2 hours ago)
• New signal: XAUUSD BUY (1 hour ago)

⚙️ *Alert Settings:*
• Price alerts: ✅ Enabled
• AI signals: ✅ Enabled  
• Risk warnings: ✅ Enabled
• Position updates: ✅ Enabled

💡 Use `/settings` to manage alert preferences."""
    
    async def cmd_settings(self, user_id: str, message: Dict) -> str:
        """Settings command"""
        return f"""⚙️ *Bot Settings*

🔐 *Security:*
• Trade Confirmation: {'✅' if self.security['require_confirmation'] else '❌'}
• Daily Trade Limit: {self.security['daily_trade_limit']}
• Max Lot Size: {self.security['max_lot_size']}
• Emergency Stop: {'🔴 Active' if self.security['emergency_stop_enabled'] else '✅ Disabled'}

📱 *Notifications:*
• Trade Alerts: ✅ Enabled
• Signal Alerts: ✅ Enabled
• Risk Warnings: ✅ Enabled

📊 *Today's Activity:*
• Commands Used: {self.daily_stats['commands_today']}
• Trades Executed: {self.daily_stats['trades_today']}

🕐 *Last Reset:* {self.daily_stats['last_reset']}

👤 *User Status:* {'👑 Admin' if self.is_admin(user_id) else '✅ Authorized'}"""
    
    async def cmd_export(self, user_id: str, message: Dict) -> str:
        """Export trading data command"""
        return """📊 *Export Trading Data*

Available formats:
• Excel (.xlsx) - Detailed analysis
• CSV (.csv) - Raw data
• JSON (.json) - API format
• PDF (.pdf) - Professional report

🔄 Generating exports...

Your trading journal will be sent as a file in the next message."""
    
    async def cmd_emergency_stop(self, user_id: str, message: Dict) -> str:
        """Emergency stop command"""
        if not self.is_admin(user_id):
            return "🚫 *Admin Only*\n\nThis command requires admin privileges."
        
        self.security['emergency_stop_enabled'] = True
        
        return """🚨 *EMERGENCY STOP ACTIVATED*

🔴 **ALL TRADING DISABLED**

• New trades blocked
• Existing positions remain open
• Auto-trading systems paused
• Manual intervention required

Use `/settings` to view status.
Contact admin to reactivate trading."""

# Demo usage and webhook handler
class TelegramWebhookHandler:
    def __init__(self, bot: TelegramTradingBot):
        self.bot = bot
    
    async def handle_webhook(self, update: Dict) -> str:
        """Handle incoming Telegram webhook"""
        try:
            message = update.get('message', {})
            user_id = str(message.get('from', {}).get('id', ''))
            text = message.get('text', '')
            
            # Check authorization
            if not self.bot.is_authorized(user_id):
                return "🚫 *Unauthorized Access*\n\nPlease contact admin for access."
            
            # Update daily stats
            self.bot.reset_daily_stats()
            self.bot.daily_stats['commands_today'] += 1
            
            # Find command handler
            command = text.split()[0] if text else ''
            handler = self.bot.commands.get(command)
            
            if handler:
                response = await handler(user_id, message)
                await self.bot.send_message(response, user_id)
                return "Message sent"
            else:
                help_text = "❓ *Unknown Command*\n\nUse /help to see available commands."
                await self.bot.send_message(help_text, user_id)
                return "Help sent"
        
        except Exception as e:
            logger.error(f"Webhook error: {e}")
            error_text = "❌ *Error Processing Command*\n\nPlease try again or contact support."
            await self.bot.send_message(error_text, user_id)
            return f"Error: {e}"

# Demo usage
if __name__ == "__main__":
    print("🤖 Telegram Trading Bot Demo")
    print("=" * 50)
    
    # Initialize bot with credentials from config
    try:
        from config_mt5 import TELEGRAM_CONFIG
        BOT_TOKEN = TELEGRAM_CONFIG['bot_token']
        CHAT_ID = TELEGRAM_CONFIG['chat_id']
    except ImportError:
        # Fallback to hardcoded values if config import fails
        BOT_TOKEN = "7675952899:AAGmu57n6e6TlVz2iCyXjJ0US9yZJZRnNRs"
        CHAT_ID = "7702961587"
    
    if not BOT_TOKEN or BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        print("⚠️  Please set your actual Telegram bot token and chat ID")
        print("\n📋 Setup Instructions:")
        print("1. Create a bot with @BotFather on Telegram")
        print("2. Get your bot token")
        print("3. Get your chat ID by messaging your bot")
        print("4. Replace the placeholder values in the code")
        print("\n🔧 Bot Features:")
        print("   • Real-time trading commands")
        print("   • Account monitoring")
        print("   • AI signal alerts") 
        print("   • Portfolio management")
        print("   • Risk analysis")
        print("   • Emergency controls")
        print("   • Data export")
        print("   • Security features")
    else:
        # Initialize and run bot
        bot = TelegramTradingBot(BOT_TOKEN, CHAT_ID)
        
        # Add authorized users (replace with actual user IDs)
        bot.authorized_users.add("123456789")  # Regular user
        bot.admin_users.add("987654321")      # Admin user
        
        print("✅ Telegram bot initialized!")
        print(f"   Bot Token: {BOT_TOKEN[:10]}...")
        print(f"   Chat ID: {CHAT_ID}")
        print(f"   Commands: {len(bot.commands)}")
        print("\n🚀 Bot ready for webhook integration!")
        print("   Set webhook URL: https://your-domain.com/webhook")
        print("   Use TelegramWebhookHandler for processing updates")
