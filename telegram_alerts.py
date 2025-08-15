import requests
import json
from datetime import datetime
from config_mt5 import TELEGRAM_CONFIG

class TelegramAlert:
    def __init__(self):
        self.enabled = TELEGRAM_CONFIG.get("enabled", False)
        self.bot_token = TELEGRAM_CONFIG.get("bot_token", "")
        self.chat_id = TELEGRAM_CONFIG.get("chat_id", "")
        self.base_url = f"https://api.telegram.org/bot{self.bot_token}"
        
        if self.enabled and not (self.bot_token and self.chat_id):
            print("⚠️ Telegram alerts enabled but token/chat_id missing")
            self.enabled = False
    
    def send_message(self, message, parse_mode="Markdown"):
        """Send a message to Telegram"""
        if not self.enabled:
            return False
            
        try:
            url = f"{self.base_url}/sendMessage"
            data = {
                "chat_id": self.chat_id,
                "text": message,
                "parse_mode": parse_mode,
                "disable_web_page_preview": True
            }
            
            response = requests.post(url, data=data, timeout=10)
            response.raise_for_status()
            
            return True
            
        except Exception as e:
            print(f"❌ Telegram alert failed: {e}")
            return False
    
    def send_trade_alert(self, action, symbol, price, confidence, ai_prediction=None, lot_size=None, sl=None, tp=None, result=None):
        """Send trade execution alert"""
        if not self.enabled or not TELEGRAM_CONFIG.get("send_on_trade", True):
            return False
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Determine emoji based on action
        emoji = "🟢" if action == "BUY" else "🔴" if action == "SELL" else "⚪"
        
        # Confidence level emoji
        conf_emoji = "🔥" if confidence > 0.7 else "💪" if confidence > 0.5 else "🤔"
        
        message = f"""🤖 *AI Trading Bot Alert* {emoji}

📊 *Trade Details:*
• Action: *{action}*
• Symbol: `{symbol}`
• Price: `${price:.2f}`
• Lot Size: `{lot_size or 'N/A'}`

🧠 *AI Analysis:*
• Prediction: *{ai_prediction or 'N/A'}* {conf_emoji}
• Confidence: `{confidence:.1%}`

⚖️ *Risk Management:*
• Stop Loss: `{sl or 'N/A'}`
• Take Profit: `{tp or 'N/A'}`

🕐 Time: `{timestamp}`"""

        # Add execution result if available
        if result:
            if isinstance(result, dict):
                if result.get("success"):
                    message += f"\n\n✅ *Execution: SUCCESS*"
                    if result.get("ticket"):
                        message += f"\n• Ticket: `{result['ticket']}`"
                else:
                    message += f"\n\n❌ *Execution: FAILED*"
                    message += f"\n• Error: `{result.get('message', 'Unknown error')}`"
            else:
                # Handle string result
                message += f"\n\n📋 *Status: {result}*"
        
        return self.send_message(message)
    
    def send_position_alert(self, action, position_info):
        """Send position update alert (open/close)"""
        if not self.enabled:
            return False
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        emoji = "📈" if action == "OPENED" else "📉" if action == "CLOSED" else "📊"
        
        message = f"""🤖 *Position Update* {emoji}

📊 *Position {action}:*
• Ticket: `{position_info.get('ticket', 'N/A')}`
• Symbol: `{position_info.get('symbol', 'N/A')}`
• Type: *{position_info.get('type', 'N/A')}*
• Volume: `{position_info.get('volume', 'N/A')}`
• Price: `${position_info.get('price', 0):.2f}`"""

        if action == "CLOSED" and position_info.get('profit') is not None:
            profit = position_info.get('profit', 0)
            profit_emoji = "💰" if profit > 0 else "💸" if profit < 0 else "➖"
            message += f"\n• Profit: `${profit:.2f}` {profit_emoji}"
        
        message += f"\n\n🕐 Time: `{timestamp}`"
        
        return self.send_message(message)
    
    def send_account_alert(self, balance, equity, margin_level, positions_count):
        """Send account status alert"""
        if not self.enabled:
            return False
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # Determine status emoji based on margin level
        status_emoji = "🟢" if margin_level > 300 else "🟡" if margin_level > 150 else "🔴"
        
        message = f"""💰 *Account Status* {status_emoji}

📊 *Account Info:*
• Balance: `${balance:.2f}`
• Equity: `${equity:.2f}`
• Margin Level: `{margin_level:.1f}%`
• Open Positions: `{positions_count}`

🕐 Time: `{timestamp}`"""

        # Add warning for low margin
        if margin_level < 150:
            message += f"\n\n⚠️ *WARNING: Low margin level!*"
        
        return self.send_message(message)
    
    def send_error_alert(self, error_type, error_message, details=None):
        """Send error alert"""
        if not self.enabled or not TELEGRAM_CONFIG.get("send_on_error", True):
            return False
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        message = f"""🚨 *Bot Error Alert*

❌ *Error Type:* `{error_type}`
📝 *Message:* `{error_message}`"""

        if details:
            message += f"\n📋 *Details:* `{details}`"
        
        message += f"\n\n🕐 Time: `{timestamp}`"
        
        return self.send_message(message)
    
    def send_daily_summary(self, trades_today, total_profit, win_rate, current_positions):
        """Send daily trading summary"""
        if not self.enabled or not TELEGRAM_CONFIG.get("send_daily_summary", True):
            return False
        
        today = datetime.now().strftime("%Y-%m-%d")
        profit_emoji = "💰" if total_profit > 0 else "💸" if total_profit < 0 else "➖"
        
        message = f"""📊 *Daily Summary - {today}*

📈 *Trading Results:*
• Total Trades: `{trades_today}`
• Total Profit: `${total_profit:.2f}` {profit_emoji}
• Win Rate: `{win_rate:.1%}`
• Current Positions: `{current_positions}`

🤖 *AI Bot Performance Report*"""
        
        return self.send_message(message)
    
    def send_startup_alert(self, bot_version, ai_status, account_type):
        """Send bot startup notification"""
        if not self.enabled:
            return False
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        message = f"""🚀 *AI Trading Bot Started*

🤖 *Bot Info:*
• Version: `{bot_version}`
• AI Status: *{ai_status}*
• Account: `{account_type}`

🕐 Started: `{timestamp}`

Ready for trading! 📈"""
        
        return self.send_message(message)
    
    def test_connection(self):
        """Test Telegram bot connection"""
        if not self.enabled:
            return False
        
        test_message = f"""🧪 *Test Message*

✅ Telegram bot is working correctly!
🕐 Time: `{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}`

🤖 AI Trading Bot is ready to send alerts."""
        
        success = self.send_message(test_message)
        
        if success:
            print("✅ Telegram test message sent successfully")
        else:
            print("❌ Telegram test message failed")
        
        return success

# Test function
def test_telegram_alerts():
    """Test all Telegram alert functions"""
    print("🧪 Testing Telegram Alert System...")
    
    telegram = TelegramAlert()
    
    if not telegram.enabled:
        print("⚠️ Telegram alerts disabled - skipping tests")
        return
    
    # Test basic connection
    telegram.test_connection()
    
    # Test trade alert
    telegram.send_trade_alert(
        action="BUY",
        symbol="BTCUSD", 
        price=45000,
        confidence=0.85,
        ai_prediction="BUY",
        lot_size=0.01,
        sl=44500,
        tp=46000,
        result={"success": True, "ticket": "12345"}
    )
    
    # Test error alert
    telegram.send_error_alert(
        error_type="Connection Error",
        error_message="Failed to connect to MT5",
        details="Server timeout after 30 seconds"
    )
    
    # Test account alert
    telegram.send_account_alert(
        balance=1000.0,
        equity=1050.0,
        margin_level=250.0,
        positions_count=2
    )

if __name__ == "__main__":
    # Fake Signal Test - Prove alerts work without touching MT5
    print("🧪 Running Fake Signal Test...")
    print("📱 Testing Telegram alerts without MT5 connection")
    
    telegram = TelegramAlert()
    
    if not telegram.enabled:
        print("❌ Telegram alerts are disabled")
        exit(1)
    
    # Test 1: Simple test message
    print("\n📤 Sending test message...")
    success = telegram.send_message("✅ Test Alert: Your trading bot is alive and sending messages!")
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    
    # Test 2: Fake trade alert
    print("\n📊 Sending fake trade alert...")
    success = telegram.send_trade_alert(
        action="BUY",
        symbol="BTCUSD",
        price=95234.56,
        confidence=0.87,
        ai_prediction="BULLISH",
        lot_size=0.01,
        sl=94500.00,
        tp=96500.00,
        result="EXECUTED"
    )
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    
    # Test 3: Fake error alert  
    print("\n🚨 Sending fake error alert...")
    success = telegram.send_error_alert(
        error_type="Test Error",
        error_message="This is a fake error to test alerts",
        details="No real error occurred - just testing!"
    )
    print(f"   Result: {'✅ Success' if success else '❌ Failed'}")
    
    print("\n🎉 Fake signal test completed!")
    print("📱 Check your Telegram chat @AtlasTraderAIBot for the test messages")
