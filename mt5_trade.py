import MetaTrader5 as mt5
from datetime import datetime
import time

class MT5Trader:
    def __init__(self, mt5_connection):
        self.mt5_conn = mt5_connection
        self.magic_number = 234000  # Unique identifier for bot trades
        
    def place_buy_order(self, symbol, lot_size, sl_points=None, tp_points=None):
        """Place a BUY market order"""
        if not self.mt5_conn.connected:
            return {"success": False, "message": "Not connected to MT5"}
            
        try:
            # Get current price
            tick = mt5.symbol_info_tick(symbol)
            if not tick:
                return {"success": False, "message": f"Failed to get price for {symbol}"}
            
            price = tick.ask
            symbol_info = mt5.symbol_info(symbol)
            
            if not symbol_info:
                return {"success": False, "message": f"Symbol {symbol} not found"}
            
            # Calculate SL and TP prices
            sl_price = None
            tp_price = None
            
            if sl_points:
                sl_price = price - (sl_points * symbol_info.point)
            
            if tp_points:
                tp_price = price + (tp_points * symbol_info.point)
            
            # Prepare order request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": lot_size,
                "type": mt5.ORDER_TYPE_BUY,
                "price": price,
                "deviation": 10,
                "magic": self.magic_number,
                "comment": "AI Bot BUY",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Add SL/TP if specified
            if sl_price:
                request["sl"] = sl_price
            if tp_price:
                request["tp"] = tp_price
            
            # Send order
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                return {
                    "success": False, 
                    "message": f"Order failed: {result.comment}",
                    "retcode": result.retcode
                }
            
            return {
                "success": True,
                "message": "BUY order executed successfully",
                "ticket": result.order,
                "price": result.price,
                "volume": result.volume,
                "sl": sl_price,
                "tp": tp_price
            }
            
        except Exception as e:
            return {"success": False, "message": f"Error placing BUY order: {e}"}
    
    def place_sell_order(self, symbol, lot_size, sl_points=None, tp_points=None):
        """Place a SELL market order"""
        if not self.mt5_conn.connected:
            return {"success": False, "message": "Not connected to MT5"}
            
        try:
            # Get current price
            tick = mt5.symbol_info_tick(symbol)
            if not tick:
                return {"success": False, "message": f"Failed to get price for {symbol}"}
            
            price = tick.bid
            symbol_info = mt5.symbol_info(symbol)
            
            if not symbol_info:
                return {"success": False, "message": f"Symbol {symbol} not found"}
            
            # Calculate SL and TP prices
            sl_price = None
            tp_price = None
            
            if sl_points:
                sl_price = price + (sl_points * symbol_info.point)
            
            if tp_points:
                tp_price = price - (tp_points * symbol_info.point)
            
            # Prepare order request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": lot_size,
                "type": mt5.ORDER_TYPE_SELL,
                "price": price,
                "deviation": 10,
                "magic": self.magic_number,
                "comment": "AI Bot SELL",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Add SL/TP if specified
            if sl_price:
                request["sl"] = sl_price
            if tp_price:
                request["tp"] = tp_price
            
            # Send order
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                return {
                    "success": False, 
                    "message": f"Order failed: {result.comment}",
                    "retcode": result.retcode
                }
            
            return {
                "success": True,
                "message": "SELL order executed successfully",
                "ticket": result.order,
                "price": result.price,
                "volume": result.volume,
                "sl": sl_price,
                "tp": tp_price
            }
            
        except Exception as e:
            return {"success": False, "message": f"Error placing SELL order: {e}"}
    
    def close_position(self, ticket):
        """Close a specific position by ticket"""
        if not self.mt5_conn.connected:
            return {"success": False, "message": "Not connected to MT5"}
            
        try:
            # Get position info
            position = mt5.positions_get(ticket=ticket)
            if not position:
                return {"success": False, "message": f"Position {ticket} not found"}
            
            position = position[0]
            
            # Prepare close request
            if position.type == mt5.ORDER_TYPE_BUY:
                order_type = mt5.ORDER_TYPE_SELL
                price = mt5.symbol_info_tick(position.symbol).bid
            else:
                order_type = mt5.ORDER_TYPE_BUY
                price = mt5.symbol_info_tick(position.symbol).ask
            
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": position.symbol,
                "volume": position.volume,
                "type": order_type,
                "position": ticket,
                "price": price,
                "deviation": 10,
                "magic": self.magic_number,
                "comment": "AI Bot Close",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                return {
                    "success": False, 
                    "message": f"Close failed: {result.comment}",
                    "retcode": result.retcode
                }
            
            return {
                "success": True,
                "message": f"Position {ticket} closed successfully",
                "profit": result.profit if hasattr(result, 'profit') else 0
            }
            
        except Exception as e:
            return {"success": False, "message": f"Error closing position: {e}"}
    
    def close_all_positions(self, symbol=None):
        """Close all positions or positions for a specific symbol"""
        if not self.mt5_conn.connected:
            return {"success": False, "message": "Not connected to MT5"}
            
        try:
            # Get all positions
            if symbol:
                positions = mt5.positions_get(symbol=symbol)
            else:
                positions = mt5.positions_get()
            
            if not positions:
                return {"success": True, "message": "No positions to close", "closed": 0}
            
            closed_count = 0
            total_profit = 0
            
            for position in positions:
                # Only close positions created by this bot
                if position.magic == self.magic_number:
                    result = self.close_position(position.ticket)
                    if result["success"]:
                        closed_count += 1
                        total_profit += result.get("profit", 0)
            
            return {
                "success": True,
                "message": f"Closed {closed_count} positions",
                "closed": closed_count,
                "total_profit": total_profit
            }
            
        except Exception as e:
            return {"success": False, "message": f"Error closing positions: {e}"}
    
    def get_position_info(self, symbol=None):
        """Get detailed information about open positions"""
        if not self.mt5_conn.connected:
            return []
            
        try:
            if symbol:
                positions = mt5.positions_get(symbol=symbol)
            else:
                positions = mt5.positions_get()
            
            if not positions:
                return []
            
            position_info = []
            for pos in positions:
                # Only include positions created by this bot
                if pos.magic == self.magic_number:
                    position_info.append({
                        "ticket": pos.ticket,
                        "symbol": pos.symbol,
                        "type": "BUY" if pos.type == mt5.ORDER_TYPE_BUY else "SELL",
                        "volume": pos.volume,
                        "open_price": pos.price_open,
                        "current_price": pos.price_current,
                        "sl": pos.sl,
                        "tp": pos.tp,
                        "profit": pos.profit,
                        "swap": pos.swap,
                        "comment": pos.comment,
                        "time": datetime.fromtimestamp(pos.time)
                    })
            
            return position_info
            
        except Exception as e:
            print(f"❌ Error getting position info: {e}")
            return []
    
    def calculate_lot_size(self, symbol, risk_percent=1.0, sl_points=100):
        """Calculate optimal lot size based on risk management"""
        if not self.mt5_conn.connected:
            return 0.01  # Default lot size
            
        try:
            account_info = mt5.account_info()
            if not account_info:
                return 0.01
            
            balance = account_info.balance
            symbol_info = mt5.symbol_info(symbol)
            
            if not symbol_info:
                return 0.01
            
            # Calculate risk amount in account currency
            risk_amount = balance * (risk_percent / 100.0)
            
            # Calculate pip value
            tick_value = symbol_info.trade_tick_value
            tick_size = symbol_info.trade_tick_size
            
            # Calculate lot size
            pip_value = tick_value / tick_size
            lot_size = risk_amount / (sl_points * pip_value)
            
            # Round to symbol's volume step
            volume_step = symbol_info.volume_step
            lot_size = round(lot_size / volume_step) * volume_step
            
            # Ensure within min/max limits
            lot_size = max(symbol_info.volume_min, lot_size)
            lot_size = min(symbol_info.volume_max, lot_size)
            
            return lot_size
            
        except Exception as e:
            print(f"❌ Error calculating lot size: {e}")
            return 0.01

# Test trading functions
def test_trading():
    """Test trading functions with demo account"""
    from mt5_connect import MT5Connection
    
    # Initialize connection
    mt5_conn = MT5Connection()
    success = mt5_conn.connect_to_mt5(124853415, "YourPassword", "OctaFX-Demo")
    
    if not success:
        print("❌ Failed to connect to MT5")
        return
    
    # Initialize trader
    trader = MT5Trader(mt5_conn)
    
    print("\n🧪 Testing Trading Functions:")
    
    # Test lot size calculation
    lot_size = trader.calculate_lot_size("BTCUSD", risk_percent=1.0, sl_points=100)
    print(f"   Calculated lot size: {lot_size}")
    
    # Test position info
    positions = trader.get_position_info()
    print(f"   Current positions: {len(positions)}")
    
    # Note: Uncomment below to test actual orders (BE CAREFUL!)
    # result = trader.place_buy_order("BTCUSD", 0.01, sl_points=100, tp_points=200)
    # print(f"   Buy order result: {result}")
    
    mt5_conn.disconnect()

if __name__ == "__main__":
    print("🚀 Testing MT5 Trading Functions...")
    test_trading()
