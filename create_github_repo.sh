#!/bin/bash

# GitHub Repository Creation Script
# This script helps create a private GitHub repository for the AI Trading Bot

echo "🚀 GitHub Repository Setup for AI Trading Bot"
echo "============================================="

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

print_status() {
    echo -e "${GREEN}[INFO]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if GitHub CLI is installed
if command -v gh &> /dev/null; then
    print_status "GitHub CLI found! Creating repository automatically..."
    
    # Create private repository
    gh repo create "AI-Trading-Bot" --private --description "Professional AI-powered trading bot with machine learning algorithms, real-time monitoring, and risk management" --clone=false
    
    if [ $? -eq 0 ]; then
        print_status "Repository created successfully!"
        
        # Add remote origin
        git remote add origin https://github.com/$(gh api user --jq .login)/AI-Trading-Bot.git
        
        # Push to GitHub
        print_status "Pushing code to GitHub..."
        git branch -M main
        git push -u origin main
        
        print_status "✅ Repository setup complete!"
        print_status "Repository URL: https://github.com/$(gh api user --jq .login)/AI-Trading-Bot"
        
    else
        print_error "Failed to create repository"
        exit 1
    fi
    
else
    print_warning "GitHub CLI not found. Please follow manual steps:"
    echo ""
    echo "1. Go to https://github.com/new"
    echo "2. Repository name: AI-Trading-Bot"
    echo "3. Description: Professional AI-powered trading bot with machine learning algorithms, real-time monitoring, and risk management"
    echo "4. Set to Private"
    echo "5. Do NOT initialize with README (we already have one)"
    echo "6. Click 'Create repository'"
    echo ""
    echo "Then run these commands:"
    echo "git remote add origin https://github.com/YOUR_USERNAME/AI-Trading-Bot.git"
    echo "git branch -M main"
    echo "git push -u origin main"
    echo ""
    print_warning "Replace YOUR_USERNAME with your actual GitHub username"
fi

echo ""
print_status "📚 Repository Features:"
echo "• Complete AI Trading Bot with ML algorithms"
echo "• Professional Telegram interface"
echo "• Real-time trade tracking and monitoring"
echo "• MT5 integration for live/demo trading"
echo "• Advanced risk management system"
echo "• Interactive web dashboard"
echo "• Mobile-responsive interface"
echo "• Comprehensive documentation"
echo "• Easy deployment scripts"
echo "• Production-ready configuration"
echo ""

print_status "🎯 Next Steps:"
echo "• Configure your MT5 account details in config_mt5.py"
echo "• Set up your Telegram bot credentials"
echo "• Test the system with demo account"
echo "• Deploy to VPS for 24/7 operation"
echo ""

print_warning "⚠️  Important Security Notes:"
echo "• Never commit real API keys or passwords"
echo "• Use environment variables for sensitive data"
echo "• Always test with demo accounts first"
echo "• Review all configurations before going live"
echo ""

print_status "Happy Trading! 🤖📈"
