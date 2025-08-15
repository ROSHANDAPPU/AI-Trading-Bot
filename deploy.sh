#!/bin/bash

# AI Trading Bot Deployment Script
# This script sets up the trading bot environment

set -e

echo "🤖 AI Trading Bot Deployment Script"
echo "=================================="

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Function to print colored output
print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if Python 3 is installed
if ! command -v python3 &> /dev/null; then
    print_error "Python 3 is not installed. Please install Python 3.8 or higher."
    exit 1
fi

# Check Python version
PYTHON_VERSION=$(python3 -c "import sys; print(sys.version_info[:2])")
if [[ "$PYTHON_VERSION" < "(3, 8)" ]]; then
    print_error "Python 3.8 or higher is required. Current version: $PYTHON_VERSION"
    exit 1
fi

print_status "Python version check passed ✓"

# Check if pip is installed
if ! command -v pip3 &> /dev/null; then
    print_error "pip3 is not installed. Please install pip3."
    exit 1
fi

print_status "pip3 check passed ✓"

# Create virtual environment
if [ ! -d ".venv" ]; then
    print_status "Creating virtual environment..."
    python3 -m venv .venv
    print_status "Virtual environment created ✓"
else
    print_warning "Virtual environment already exists"
fi

# Activate virtual environment
print_status "Activating virtual environment..."
source .venv/bin/activate

# Upgrade pip
print_status "Upgrading pip..."
pip install --upgrade pip

# Install requirements
if [ -f "requirements.txt" ]; then
    print_status "Installing Python dependencies..."
    pip install -r requirements.txt
    print_status "Dependencies installed ✓"
else
    print_error "requirements.txt not found!"
    exit 1
fi

# Create models directory
if [ ! -d "models" ]; then
    print_status "Creating models directory..."
    mkdir models
    print_status "Models directory created ✓"
fi

# Create exports directory
if [ ! -d "exports" ]; then
    print_status "Creating exports directory..."
    mkdir exports
    print_status "Exports directory created ✓"
fi

# Check if config exists
if [ ! -f "config_mt5.py" ]; then
    print_warning "config_mt5.py not found. Copying template..."
    if [ -f "config_mt5.py.example" ]; then
        cp config_mt5.py.example config_mt5.py
        print_warning "Please edit config_mt5.py with your actual credentials!"
    else
        print_error "config_mt5.py.example not found!"
    fi
else
    print_status "Configuration file found ✓"
fi

# Test imports
print_status "Testing critical imports..."
python3 -c "
import telegram
import numpy
import pandas
import sklearn
print('✓ All critical packages imported successfully')
" 2>/dev/null || {
    print_error "Some packages failed to import. Please check the installation."
    exit 1
}

print_status "Import test passed ✓"

# Create service file for systemd (Linux)
if [[ "$OSTYPE" == "linux-gnu"* ]]; then
    print_status "Creating systemd service file..."
    cat > ai-trading-bot.service << EOF
[Unit]
Description=AI Trading Bot
After=network.target

[Service]
Type=simple
User=$USER
WorkingDirectory=$(pwd)
ExecStart=$(pwd)/.venv/bin/python $(pwd)/enhanced_telegram_bot_with_tracking.py
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF
    print_status "Service file created: ai-trading-bot.service"
    print_warning "To install: sudo cp ai-trading-bot.service /etc/systemd/system/"
fi

# Check if Node.js is installed (for dashboard)
if command -v node &> /dev/null; then
    print_status "Node.js found - Dashboard support available ✓"
    if [ -f "package.json" ]; then
        print_status "Installing Node.js dependencies..."
        npm install
        print_status "Node.js dependencies installed ✓"
    fi
else
    print_warning "Node.js not found - Dashboard will not be available"
fi

print_status ""
print_status "🎉 Deployment completed successfully!"
print_status ""
print_status "Next steps:"
print_status "1. Edit config_mt5.py with your MT5 and Telegram credentials"
print_status "2. Test the setup: python test_mt5_connection.py"
print_status "3. Start the bot: python enhanced_telegram_bot_with_tracking.py"
print_status ""
print_warning "⚠️  Remember to use demo account for testing first!"
print_status ""

# Create a quick test script
cat > quick_test.py << 'EOF'
#!/usr/bin/env python3
"""Quick test script to verify installation"""

def test_imports():
    try:
        import telegram
        print("✓ Telegram bot library")
        
        import numpy
        print("✓ NumPy")
        
        import pandas
        print("✓ Pandas")
        
        import sklearn
        print("✓ Scikit-learn")
        
        try:
            import MetaTrader5 as mt5
            print("✓ MetaTrader5")
        except ImportError:
            print("⚠ MetaTrader5 (optional - for live trading)")
        
        print("\n🎉 All imports successful!")
        return True
        
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_config():
    try:
        from config_mt5 import TELEGRAM_CONFIG, MT5_ACCOUNTS
        
        if TELEGRAM_CONFIG.get('bot_token') and TELEGRAM_CONFIG.get('chat_id'):
            print("✓ Telegram configuration found")
        else:
            print("⚠ Telegram configuration incomplete")
        
        if MT5_ACCOUNTS:
            print("✓ MT5 accounts configured")
        else:
            print("⚠ MT5 accounts not configured")
            
        return True
        
    except ImportError:
        print("❌ config_mt5.py not found or invalid")
        return False

if __name__ == "__main__":
    print("🧪 Running quick tests...\n")
    
    print("Testing imports:")
    import_success = test_imports()
    
    print("\nTesting configuration:")
    config_success = test_config()
    
    if import_success and config_success:
        print("\n🎯 Ready to start trading!")
    else:
        print("\n⚠️  Please fix the issues above before starting")
EOF

chmod +x quick_test.py
print_status "Created quick_test.py for testing your setup"
print_status "Run: python quick_test.py"
