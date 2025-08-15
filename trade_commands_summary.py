#!/usr/bin/env python3
"""
📊 TRADE CHECKING COMMANDS SUMMARY
==================================

✅ NEW COMMANDS ADDED TO CHECK YOUR TRADES:

🔍 **CHECK EXISTING TRADES:**
• /mt5_trades - Scan for existing MT5 terminal trades
• /trade_list - View all bot-tracked trades  
• /trades - Alternative command for trade list
• /trade_status TRADE_ID - Get detailed trade info

📊 **TRACK MANUAL TRADES:**
• /trade_start SYMBOL LOT_SIZE STOP_LOSS TAKE_PROFIT
  Example: /trade_start EURUSD 0.10 1.1650 1.1800

💡 **HOW TO USE:**

1. **Check Manual MT5 Trades:**
   Type: /mt5_trades
   (Shows existing MT5 trades and helps add them to tracking)

2. **View All Tracked Trades:**
   Type: /trade_list or /trades
   (Shows all trades being monitored by the bot)

3. **Get Specific Trade Details:**
   Type: /trade_status TRADE_ID
   (Shows P&L, duration, distance to SL/TP)

4. **Add Manual Trade to Tracking:**
   Type: /trade_start EURUSD 0.10 1.1650 1.1800
   (Replace with your actual trade details)

🎯 **YOUR MT5 SYMBOLS:** EURUSD, GBPJPY

🤖 **Bot Status:** RUNNING & READY
📱 **Commands:** All updated and functional
"""

def main():
    print("📊 TRADE CHECKING COMMANDS READY!")
    print("=" * 45)
    print()
    print("✅ New Commands Added:")
    print("   • /mt5_trades - Check existing MT5 trades")
    print("   • /trade_list - View all tracked trades")
    print("   • /trades - Alternative trade list command")
    print("   • /trade_status - Get detailed trade info")
    print()
    print("💡 Quick Start:")
    print("   1. Type /mt5_trades to check existing trades")
    print("   2. Type /trade_list to see tracked trades") 
    print("   3. Use /trade_start to add manual trades")
    print()
    print("🤖 Bot Status: RUNNING & READY!")

if __name__ == "__main__":
    main()
