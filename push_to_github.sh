#!/bin/bash

# AI Trading Bot - GitHub Push Script
# Replace YOUR_USERNAME with your actual GitHub username

echo "🚀 Pushing AI Trading Bot to GitHub..."
echo "===================================="

# Check if user provided username
if [ -z "$1" ]; then
    echo "❌ Please provide your GitHub username"
    echo "Usage: ./push_to_github.sh YOUR_USERNAME"
    echo ""
    echo "Example: ./push_to_github.sh hilasmic"
    exit 1
fi

USERNAME=$1
REPO_URL="https://github.com/$USERNAME/AI-Trading-Bot.git"

echo "📋 Repository Details:"
echo "Username: $USERNAME"
echo "Repository: AI-Trading-Bot"
echo "URL: $REPO_URL"
echo ""

# Confirm before proceeding
read -p "Is this correct? (y/n): " -n 1 -r
echo ""
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ Cancelled"
    exit 1
fi

echo ""
echo "🔧 Configuring remote origin..."
git remote add origin $REPO_URL

echo "🔄 Setting main branch..."
git branch -M main

echo "📤 Pushing to GitHub..."
git push -u origin main

if [ $? -eq 0 ]; then
    echo ""
    echo "🎉 SUCCESS! Your AI Trading Bot is now on GitHub!"
    echo ""
    echo "🔗 Repository URL: https://github.com/$USERNAME/AI-Trading-Bot"
    echo ""
    echo "✅ What's included:"
    echo "• Complete AI Trading Bot with ML algorithms"
    echo "• Professional Telegram interface (20+ commands)"
    echo "• Real-time trade tracking system"
    echo "• MT5 integration capabilities"
    echo "• Interactive web dashboard"
    echo "• Comprehensive documentation (9 guides)"
    echo "• Easy deployment scripts"
    echo "• Mobile-responsive interface"
    echo ""
    echo "🎯 Next steps:"
    echo "1. Configure your MT5 credentials in config_mt5.py"
    echo "2. Set up your Telegram bot token"
    echo "3. Test with demo account"
    echo "4. Deploy to VPS for 24/7 operation"
else
    echo ""
    echo "❌ Push failed. Please check:"
    echo "1. Repository exists on GitHub"
    echo "2. You have push permissions"
    echo "3. GitHub credentials are correct"
    echo ""
    echo "You may need a Personal Access Token instead of password:"
    echo "https://github.com/settings/tokens"
fi
