# MT5 Configuration File
# Replace with your actual account credentials

MT5_ACCOUNTS = {
    "high_leverage": {
        "account": 124853415,
        "password": "YourHighLeveragePassword",
        "server": "OctaFX-Real",
        "leverage": 500,
        "min_balance": 1000  # Minimum balance to use this account
    },
    "low_leverage": {
        "account": 124853473,
        "password": "YourLowLeveragePassword", 
        "server": "OctaFX-Real",
        "leverage": 100,
        "min_balance": 100   # Minimum balance to use this account
    },
    "demo": {
        "account": 95423996,  # Your MT5 Demo account
        "password": "Dxxi@R21",  # Your actual demo password
        "server": "MetaQuotes-Demo",  # Your actual demo server
        "leverage": 500,
        "min_balance": 0     # No minimum for demo
    }
}

# Trading Settings
SYMBOLS = ["EURUSD", "GBPJPY"]  # Trading pairs from MT5 connection
TRADING_CONFIG = {
    "symbol": "EURUSD",  # Default symbol
    "symbols": SYMBOLS,   # All symbols to trade
    "default_lot_size": 0.01,
    "max_lot_size": 1.0,
    "min_lot_size": 0.01,
    "stop_loss_points": 100,    # Points for stop loss
    "take_profit_points": 200,  # Points for take profit
    "max_spread": 50,           # Maximum spread in points
    "slippage": 10,             # Maximum slippage in points
}

# Risk Management
RISK_MANAGEMENT = {
    "risk_percent_per_trade": 1.0,     # Risk 1% of balance per trade
    "max_daily_risk": 5.0,             # Maximum 5% daily risk
    "max_open_positions": 3,           # Maximum simultaneous positions
    "max_drawdown_percent": 10.0,      # Stop trading if drawdown > 10%
    "min_margin_level": 200.0,         # Minimum margin level %
}

# AI Integration Settings
AI_SETTINGS = {
    "high_confidence_threshold": 0.70,  # AI confidence > 70% for priority
    "medium_confidence_threshold": 0.50, # AI confidence > 50% for consideration
    "ai_weight": 0.6,                   # Weight of AI vs technical analysis
    "enable_ai_override": True,         # Allow AI to override technical signals
    "ai_stop_loss_multiplier": 1.5,    # Multiply SL by this when AI confident
}

# AI Trading Mode Configuration
AI_TRADING_ENABLED = False  # Set True only if you want the AI to place demo trades automatically

# MT5 Demo Account (Primary Configuration)
MT5_ACCOUNT = 95423996
MT5_PASSWORD = "YOUR_DEMO_PASSWORD"  # Replace with your actual demo password
MT5_SERVER = "YourBroker-DemoServer"  # Replace with your actual demo server name

# Telegram Alerts Configuration
TELEGRAM_BOT_TOKEN = "7675952899:AAGmu57n6e6TlVz2iCyXjJ0US9yZJZRnNRs"
TELEGRAM_CHAT_ID = 7702961587

# Telegram Settings (Updated Configuration)
TELEGRAM_CONFIG = {
    "enabled": True,
    "bot_token": TELEGRAM_BOT_TOKEN,
    "chat_id": str(TELEGRAM_CHAT_ID),
    "send_on_trade": True,
    "send_on_error": True,
    "send_daily_summary": True,
}

# Dashboard Settings
DASHBOARD_CONFIG = {
    "update_interval": 5,        # Seconds between updates
    "show_mt5_positions": True,  # Show MT5 positions on dashboard
    "show_account_info": True,   # Show account balance, equity, etc.
    "enable_manual_trading": True, # Allow manual trades from dashboard
}

# Account Selection Logic
ACTIVE_ACCOUNT = "demo"  # Set to "demo", "high_leverage", or "low_leverage"

def get_recommended_account(balance):
    """
    Automatically select MT5 account based on balance
    """
    if balance >= MT5_ACCOUNTS["high_leverage"]["min_balance"]:
        return "high_leverage"
    elif balance >= MT5_ACCOUNTS["low_leverage"]["min_balance"]:
        return "low_leverage"
    else:
        return "demo"

# Validate configuration
def validate_config():
    """Validate that all required configuration is present"""
    required_fields = [
        ("MT5_ACCOUNTS", MT5_ACCOUNTS),
        ("TRADING_CONFIG", TRADING_CONFIG),
        ("RISK_MANAGEMENT", RISK_MANAGEMENT),
        ("AI_SETTINGS", AI_SETTINGS),
    ]
    
    for field_name, field_value in required_fields:
        if not field_value:
            raise ValueError(f"Configuration field {field_name} is empty")
    
    # Check account credentials
    for account_name, account_info in MT5_ACCOUNTS.items():
        if not all(key in account_info for key in ["account", "password", "server"]):
            raise ValueError(f"Account {account_name} missing required credentials")
    
    print("✅ MT5 Configuration validated successfully")
    return True

# Environment-specific overrides
import os

# Override with environment variables if available
if os.getenv("MT5_HIGH_LEVERAGE_ACCOUNT"):
    MT5_ACCOUNTS["high_leverage"]["account"] = int(os.getenv("MT5_HIGH_LEVERAGE_ACCOUNT"))

if os.getenv("MT5_HIGH_LEVERAGE_PASSWORD"):
    MT5_ACCOUNTS["high_leverage"]["password"] = os.getenv("MT5_HIGH_LEVERAGE_PASSWORD")

if os.getenv("MT5_LOW_LEVERAGE_ACCOUNT"):
    MT5_ACCOUNTS["low_leverage"]["account"] = int(os.getenv("MT5_LOW_LEVERAGE_ACCOUNT"))

if os.getenv("MT5_LOW_LEVERAGE_PASSWORD"):
    MT5_ACCOUNTS["low_leverage"]["password"] = os.getenv("MT5_LOW_LEVERAGE_PASSWORD")

if os.getenv("TELEGRAM_BOT_TOKEN"):
    TELEGRAM_CONFIG["bot_token"] = os.getenv("TELEGRAM_BOT_TOKEN")
    TELEGRAM_CONFIG["enabled"] = True
else:
    # Use configured token
    TELEGRAM_CONFIG["bot_token"] = TELEGRAM_BOT_TOKEN
    TELEGRAM_CONFIG["enabled"] = True

if os.getenv("TELEGRAM_CHAT_ID"):
    TELEGRAM_CONFIG["chat_id"] = os.getenv("TELEGRAM_CHAT_ID")
else:
    # Use configured chat ID
    TELEGRAM_CONFIG["chat_id"] = str(TELEGRAM_CHAT_ID)

# Print configuration summary
if __name__ == "__main__":
    print("🔧 MT5 Configuration Summary:")
    print(f"   Available Accounts: {list(MT5_ACCOUNTS.keys())}")
    print(f"   Trading Symbol: {TRADING_CONFIG['symbol']}")
    print(f"   Risk per Trade: {RISK_MANAGEMENT['risk_percent_per_trade']}%")
    print(f"   AI High Confidence: {AI_SETTINGS['high_confidence_threshold']}")
    print(f"   Telegram Enabled: {TELEGRAM_CONFIG['enabled']}")
    
    # Test account selection
    for balance in [50, 500, 2000]:
        recommended = get_recommended_account(balance)
        print(f"   Balance ${balance} -> {recommended} account")
    
    try:
        validate_config()
    except Exception as e:
        print(f"❌ Configuration error: {e}")
