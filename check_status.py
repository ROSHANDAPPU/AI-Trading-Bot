#!/usr/bin/env python3
"""
Trading Bot Status Monitor
Check if trading bots are running and their status
"""

import subprocess
import requests
import time
from datetime import datetime

def check_demo_bot_status():
    """Check if trading bot is running"""
    try:
        # Check for both demo bot and live market bot
        result1 = subprocess.run(['pgrep', '-f', 'demo_trading_bot.py'], 
                              capture_output=True, text=True)
        result2 = subprocess.run(['pgrep', '-f', 'live_market_bot.py'], 
                              capture_output=True, text=True)
        
        demo_running = len(result1.stdout.strip()) > 0
        live_running = len(result2.stdout.strip()) > 0
        
        return demo_running or live_running
    except:
        return False

def check_server_status():
    """Check if dashboard server is running"""
    try:
        response = requests.get('http://localhost:3001/api/status', timeout=5)
        return response.status_code == 200
    except:
        return False

def check_telegram_connection():
    """Test Telegram bot connection"""
    try:
        from config_mt5 import TELEGRAM_CONFIG
        import requests
        
        url = f"https://api.telegram.org/bot{TELEGRAM_CONFIG['bot_token']}/getMe"
        response = requests.get(url, timeout=10)
        return response.json().get('ok', False)
    except:
        return False

def show_running_processes():
    """Show trading-related processes"""
    try:
        result = subprocess.run(['pgrep', '-f', '(demo_trading_bot|server.js|node)'], 
                              capture_output=True, text=True)
        pids = result.stdout.strip().split('\n') if result.stdout.strip() else []
        
        print("🔍 Running Processes:")
        if pids and pids[0]:
            for pid in pids:
                if pid:
                    # Get process details
                    proc_result = subprocess.run(['ps', '-p', pid, '-o', 'pid,command'], 
                                                capture_output=True, text=True)
                    if proc_result.stdout:
                        lines = proc_result.stdout.strip().split('\n')
                        if len(lines) > 1:
                            print(f"   {lines[1]}")
        else:
            print("   No trading processes found")
    except Exception as e:
        print(f"   Error checking processes: {e}")

def main():
    """Main status check"""
    print("🔍 TRADING BOT STATUS MONITOR")
    print("=" * 50)
    print(f"🕐 Check Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print()
    
    # Check demo bot
    bot_running = check_demo_bot_status()
    print(f"🤖 Trading Bot: {'🟢 Running' if bot_running else '🔴 Stopped'}")
    
    # Check which bot is running
    try:
        result1 = subprocess.run(['pgrep', '-f', 'demo_trading_bot.py'], capture_output=True, text=True)
        result2 = subprocess.run(['pgrep', '-f', 'live_market_bot.py'], capture_output=True, text=True)
        
        if result2.stdout.strip():
            print("   📈 Live Market Bot (Real APIs) - ACTIVE")
        elif result1.stdout.strip():
            print("   🎮 Demo Trading Bot - ACTIVE")
        else:
            print("   ❌ No trading bot running")
    except:
        pass
    
    # Check server
    server_running = check_server_status()
    print(f"🌐 Dashboard Server: {'🟢 Running' if server_running else '🔴 Stopped'}")
    
    # Check Telegram
    telegram_ok = check_telegram_connection()
    print(f"📱 Telegram Bot: {'🟢 Connected' if telegram_ok else '🔴 Disconnected'}")
    
    print()
    show_running_processes()
    
    print("\n📋 Control Commands:")
    print("   • python demo_trading_bot.py    - Start demo trading bot")
    print("   • node server.js                - Start dashboard server")
    print("   • pkill -f demo_trading_bot     - Stop demo bot")
    print("   • pkill -f server.js            - Stop server")
    
    print("\n📱 Monitoring:")
    print("   • Telegram: @AtlasTraderAIBot")
    print("   • Dashboard: http://localhost:3001")
    print("   • Charts: http://localhost:3001/working_charts_dashboard.html")
    
    if bot_running and server_running and telegram_ok:
        print("\n🎉 All systems operational! Trading alerts should be working.")
    else:
        print("\n⚠️  Some systems are not running. Check the status above.")

if __name__ == "__main__":
    main()
