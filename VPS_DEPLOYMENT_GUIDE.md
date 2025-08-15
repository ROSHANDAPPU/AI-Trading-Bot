# 🚀 **VPS DEPLOYMENT GUIDE - 24/7 AI Trading Bot**

## 🎯 **Complete Guide: From Local to Live VPS**

---

## 🖥️ **Step 1: Choose & Setup VPS Provider**

### **Recommended Providers:**

#### **Option A: Contabo VPS** ⭐ *Best Value*
```
💰 Price: €8.99/month
🖥️ CPU: 4 vCPU 
💾 RAM: 8GB
💽 Storage: 50GB SSD
🌍 Location: EU/US
🔗 Link: contabo.com
```

#### **Option B: Vultr/Hetzner** ⭐ *Fast & Reliable*
```
💰 Price: $10-15/month
🖥️ CPU: 2-4 vCPU
💾 RAM: 4-8GB  
💽 Storage: 80GB SSD
🌍 Global locations
🔗 Link: vultr.com / hetzner.com
```

#### **Option C: AWS EC2** ⭐ *Enterprise Grade*
```
💰 Price: Free tier 12 months, then $15+/month
🖥️ CPU: 1-2 vCPU
💾 RAM: 1-4GB
💽 Storage: 30GB SSD
🌍 Global presence
🔗 Link: aws.amazon.com
```

### **Recommended Configuration:**
- **OS:** Ubuntu 22.04 LTS
- **RAM:** Minimum 4GB (8GB preferred)
- **Storage:** 40GB+ SSD
- **Location:** Close to your broker's servers

---

## 🔧 **Step 2: Initial VPS Setup**

### **A. Connect to VPS**
```bash
# Replace with your VPS IP and username
ssh root@YOUR_VPS_IP
```

### **B. Update System**
```bash
# Update package lists
sudo apt update && sudo apt upgrade -y

# Install essential packages
sudo apt install python3-pip git screen htop nano curl wget unzip -y

# Install Node.js (for dashboard)
curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
sudo apt install nodejs -y
```

### **C. Create Trading User**
```bash
# Create dedicated user for trading bot
sudo adduser tradingbot
sudo usermod -aG sudo tradingbot

# Switch to trading user
su - tradingbot
```

---

## 📦 **Step 3: Install Python Dependencies**

```bash
# Install Python packages
pip3 install --user MetaTrader5 pandas numpy requests scikit-learn joblib flask socketio

# Install additional packages
pip3 install --user backtesting yfinance flask-socketio

# Verify installation
python3 -c "import MetaTrader5 as mt5; print('MT5 OK')"
python3 -c "import pandas as pd; print('Pandas OK')"
```

---

## 📂 **Step 4: Upload Bot Files to VPS**

### **Option A: GitHub (Recommended)**
```bash
# Create GitHub repository (if not done)
# On your Mac:
cd /Users/hilasmic/binance_bot
git init
git add .
git commit -m "Initial AI Trading Bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ai-trading-bot.git
git push -u origin main

# On VPS:
cd ~
git clone https://github.com/YOUR_USERNAME/ai-trading-bot.git
cd ai-trading-bot
```

### **Option B: Direct File Transfer**
```bash
# From your Mac terminal:
scp -r /Users/hilasmic/binance_bot/* tradingbot@YOUR_VPS_IP:~/ai-trading-bot/
```

---

## ⚙️ **Step 5: Configure for VPS Environment**

### **A. Update config_mt5.py**
```bash
nano config_mt5.py
```

Update with your real MT5 credentials:
```python
MT5_ACCOUNTS = {
    "demo": {
        "account": 321601142,  # Your demo account
        "password": "YOUR_REAL_DEMO_PASSWORD",  # Real password here
        "server": "OctaFX-Demo",
        "leverage": 500,
        "min_balance": 0
    },
    "live": {
        "account": 124853415,  # Your live account
        "password": "YOUR_REAL_LIVE_PASSWORD",  # Real password here
        "server": "OctaFX-Real",
        "leverage": 500,
        "min_balance": 1000
    }
}

ACTIVE_ACCOUNT = "demo"  # Start with demo
```

### **B. Update Telegram Config** (Optional)
```python
TELEGRAM_CONFIG = {
    "enabled": True,  # Enable alerts
    "bot_token": "YOUR_BOT_TOKEN",
    "chat_id": "YOUR_CHAT_ID",
    "send_on_trade": True,
    "send_on_error": True,
    "send_daily_summary": True,
}
```

---

## 🏦 **Step 6: Install MetaTrader 5 on VPS**

### **A. Install Wine (Windows compatibility layer)**
```bash
# Add Wine repository
sudo dpkg --add-architecture i386
wget -nc https://dl.winehq.org/wine-builds/winehq.key
sudo apt-key add winehq.key
sudo add-apt-repository 'deb https://dl.winehq.org/wine-builds/ubuntu/ jammy main'

# Install Wine
sudo apt update
sudo apt install --install-recommends winehq-stable -y

# Configure Wine
winecfg  # Set to Windows 10 mode
```

### **B. Download & Install MetaTrader 5**
```bash
# Download MT5 installer
wget https://download.mql5.com/cdn/web/metaquotes.software.corp/mt5/mt5setup.exe

# Install MT5
wine mt5setup.exe

# Launch MT5 (run in background)
wine ~/.wine/drive_c/Program\ Files/MetaTrader\ 5/terminal64.exe &
```

### **C. Login to MT5**
1. Open MT5 terminal (via Wine)
2. File → Login to Trade Account
3. Enter your demo account details:
   - Account: 321601142
   - Password: Your demo password
   - Server: OctaFX-Demo

---

## 🚀 **Step 7: Deploy Bot with Screen**

### **A. Test Bot First**
```bash
cd ~/ai-trading-bot

# Test MT5 connection
python3 mt5_connect.py

# Test AI bot
python3 ai_mt5_bot.py
# Press Ctrl+C to stop after confirming it works
```

### **B. Run Bot in Background with Screen**
```bash
# Create screen session for trading bot
screen -S tradingbot

# Start the bot
python3 ai_mt5_bot.py

# Detach from screen: Press Ctrl+A then D
# Bot continues running in background
```

### **C. Useful Screen Commands**
```bash
# List running screens
screen -ls

# Reconnect to trading bot screen
screen -r tradingbot

# Kill screen session
screen -S tradingbot -X quit
```

---

## 🌐 **Step 8: Deploy Web Dashboard**

### **A. Install Dashboard Dependencies**
```bash
# Install Node.js dependencies
npm install express socket.io

# Or create simple Python dashboard server
```

### **B. Start Dashboard Server**
```bash
# Create dashboard screen
screen -S dashboard

# Start dashboard (modify server.js or create Python server)
node server.js
# OR
python3 -m http.server 3001

# Detach: Ctrl+A then D
```

### **C. Access Dashboard via Public IP**
```bash
# Your dashboard will be available at:
http://YOUR_VPS_IP:3001/professional

# For security, consider using nginx proxy
```

---

## 🔐 **Step 9: Security & Monitoring**

### **A. Basic Security**
```bash
# Change default SSH port
sudo nano /etc/ssh/sshd_config
# Change Port 22 to Port 2222
sudo systemctl restart ssh

# Setup firewall
sudo ufw allow 2222/tcp  # SSH
sudo ufw allow 3001/tcp  # Dashboard
sudo ufw enable
```

### **B. Monitoring Scripts**
```bash
# Create bot monitor script
cat > monitor_bot.sh << 'EOF'
#!/bin/bash
if ! screen -list | grep -q "tradingbot"; then
    echo "Bot is down, restarting..."
    cd ~/ai-trading-bot
    screen -dmS tradingbot python3 ai_mt5_bot.py
fi
EOF

chmod +x monitor_bot.sh

# Add to crontab (check every 5 minutes)
crontab -e
# Add line: */5 * * * * /home/tradingbot/monitor_bot.sh
```

---

## 📊 **Step 10: Performance Monitoring**

### **A. System Resources**
```bash
# Monitor system performance
htop

# Check disk usage
df -h

# Monitor network
netstat -tuln
```

### **B. Bot Performance**
```bash
# Check bot logs
screen -r tradingbot

# Monitor MT5 terminal
wine ~/.wine/drive_c/Program\ Files/MetaTrader\ 5/terminal64.exe
```

---

## 🚨 **Step 11: Troubleshooting**

### **Common Issues & Solutions:**

#### **MT5 Connection Failed**
```bash
# Check Wine configuration
winecfg

# Restart MT5
pkill -f terminal64.exe
wine ~/.wine/drive_c/Program\ Files/MetaTrader\ 5/terminal64.exe &
```

#### **Python Import Errors**
```bash
# Reinstall packages
pip3 install --user --upgrade MetaTrader5 pandas numpy

# Check Python path
python3 -c "import sys; print(sys.path)"
```

#### **Dashboard Not Accessible**
```bash
# Check if port is open
sudo netstat -tlnp | grep 3001

# Allow through firewall
sudo ufw allow 3001/tcp
```

---

## ✅ **Step 12: Go Live Checklist**

### **Before Going Live:**
- [ ] Bot running successfully in demo mode for 1+ week
- [ ] Positive performance in backtests
- [ ] All alerts working (Telegram)
- [ ] Dashboard accessible remotely
- [ ] VPS stable and monitored
- [ ] Risk management tested

### **Go Live Process:**
1. **Change to Live Account:**
```python
ACTIVE_ACCOUNT = "live"  # In config_mt5.py
```

2. **Start Small:**
```python
TRADING_CONFIG = {
    "default_lot_size": 0.01,  # Minimum lot size
    ...
}
```

3. **Monitor Closely:**
- Check dashboard every few hours
- Monitor Telegram alerts
- Watch MT5 terminal for trades

---

## 🎯 **Quick Deployment Commands Summary**

```bash
# VPS Setup (run once)
sudo apt update && sudo apt upgrade -y
sudo apt install python3-pip git screen nodejs npm -y
pip3 install --user MetaTrader5 pandas numpy requests scikit-learn

# Deploy Bot
git clone https://github.com/YOUR_USERNAME/ai-trading-bot.git
cd ai-trading-bot
nano config_mt5.py  # Update credentials

# Run Bot
screen -S tradingbot
python3 ai_mt5_bot.py
# Ctrl+A then D to detach

# Check Status
screen -ls
screen -r tradingbot
```

---

## 💡 **Pro Tips**

1. **Start with Demo:** Always test thoroughly before live trading
2. **Monitor Regularly:** Check bot status daily
3. **Keep Backups:** Backup config files regularly
4. **Update Carefully:** Test updates in demo first
5. **Have Kill Switch:** Know how to quickly stop the bot
6. **Document Changes:** Keep a log of configuration changes

---

## 🆘 **Emergency Procedures**

### **Stop All Trading Immediately:**
```bash
# Stop bot
screen -S tradingbot -X quit

# Close all positions manually in MT5 terminal
# Or run emergency script:
python3 emergency_close_all.py
```

### **Contact Support:**
- VPS Provider support for server issues
- Broker support for trading issues  
- Bot developer for software issues

---

**🚀 Your 24/7 AI Trading Bot is now ready for deployment!**

**Happy Trading! 💰**
