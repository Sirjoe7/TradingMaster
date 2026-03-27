import MetaTrader5 as mt5
import pandas as pd
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Tuple
from loguru import logger
import os
from dotenv import load_dotenv

load_dotenv()

class MT5Connector:
    """Handles all MetaTrader 5 operations"""
    
    def __init__(self):
        self.connected = False
        self.account_info = None
        
    def connect(self) -> bool:
        """Connect to MetaTrader 5 terminal"""
        try:
            # Initialize MT5 connection
            if not mt5.initialize():
                logger.error("MT5 initialize() failed")
                return False
            
            # Login with credentials if provided
            login = os.getenv('MT5_LOGIN')
            password = os.getenv('MT5_PASSWORD')
            server = os.getenv('MT5_SERVER')
            
            if login and password and server:
                authorized = mt5.login(int(login), password=password, server=server)
                if not authorized:
                    logger.error(f"Failed to login to MT5: {mt5.last_error()}")
                    return False
            
            self.connected = True
            self.account_info = mt5.account_info()
            logger.info(f"Connected to MT5 - Account: {self.account_info.login}")
            return True
            
        except Exception as e:
            logger.error(f"MT5 connection error: {e}")
            return False
    
    def disconnect(self):
        """Disconnect from MetaTrader 5"""
        if self.connected:
            mt5.shutdown()
            self.connected = False
            logger.info("Disconnected from MT5")
    
    def get_symbol_info(self, symbol: str) -> Optional[Dict]:
        """Get symbol information"""
        if not self.connected:
            return None
        
        try:
            symbol_info = mt5.symbol_info(symbol)
            if symbol_info is None:
                logger.error(f"Symbol {symbol} not found")
                return None
            
            return {
                'symbol': symbol_info.name,
                'bid': symbol_info.bid,
                'ask': symbol_info.ask,
                'point': symbol_info.point,
                'digits': symbol_info.digits,
                'spread': symbol_info.spread,
                'volume_min': symbol_info.volume_min,
                'volume_max': symbol_info.volume_max,
                'volume_step': symbol_info.volume_step,
                'trade_contract_size': symbol_info.trade_contract_size
            }
        except Exception as e:
            logger.error(f"Error getting symbol info for {symbol}: {e}")
            return None
    
    def get_candles(self, symbol: str, timeframe: int, count: int = 100) -> Optional[pd.DataFrame]:
        """Get candlestick data"""
        if not self.connected:
            return None
        
        try:
            candles = mt5.copy_rates_from_pos(symbol, timeframe, 0, count)
            if candles is None:
                logger.error(f"Failed to get candles for {symbol}")
                return None
            
            df = pd.DataFrame(candles)
            df['time'] = pd.to_datetime(df['time'], unit='s')
            return df
            
        except Exception as e:
            logger.error(f"Error getting candles for {symbol}: {e}")
            return None
    
    def place_order(self, symbol: str, order_type: int, volume: float, 
                   price: float, sl: float, tp: float, comment: str = "") -> Optional[Dict]:
        """Place a trade order"""
        if not self.connected:
            return None
        
        try:
            # Get symbol info for point calculation
            symbol_info = self.get_symbol_info(symbol)
            if symbol_info is None:
                return None
            
            # Prepare order request
            request = {
                "action": mt5.TRADE_ACTION_DEAL,
                "symbol": symbol,
                "volume": volume,
                "type": order_type,
                "price": price,
                "sl": sl,
                "tp": tp,
                "deviation": 20,
                "magic": 234000,
                "comment": comment,
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            # Send order
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Order failed: {result.retcode}, {result.comment}")
                return None
            
            logger.info(f"Order placed successfully: {result.order}")
            return {
                'order_id': result.order,
                'symbol': symbol,
                'type': 'BUY' if order_type == mt5.ORDER_TYPE_BUY else 'SELL',
                'volume': volume,
                'price': result.price,
                'sl': sl,
                'tp': tp,
                'profit': result.profit,
                'comment': comment
            }
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return None
    
    def get_positions(self) -> List[Dict]:
        """Get open positions"""
        if not self.connected:
            return []
        
        try:
            positions = mt5.positions_get()
            if positions is None:
                return []
            
            result = []
            for pos in positions:
                result.append({
                    'ticket': pos.ticket,
                    'symbol': pos.symbol,
                    'type': 'BUY' if pos.type == mt5.POSITION_TYPE_BUY else 'SELL',
                    'volume': pos.volume,
                    'price_open': pos.price_open,
                    'price_current': pos.price_current,
                    'sl': pos.sl,
                    'tp': pos.tp,
                    'profit': pos.profit,
                    'time': pd.to_datetime(pos.time, unit='s')
                })
            
            return result
            
        except Exception as e:
            logger.error(f"Error getting positions: {e}")
            return []
    
    def close_position(self, ticket: int) -> bool:
        """Close a position"""
        if not self.connected:
            return False
        
        try:
            position = mt5.positions_get(ticket=ticket)
            if not position:
                logger.error(f"Position {ticket} not found")
                return False
            
            position = position[0]
            
            # Prepare close request
            if position.type == mt5.POSITION_TYPE_BUY:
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
                "position": position.ticket,
                "price": price,
                "deviation": 20,
                "magic": 234000,
                "comment": "Close position",
                "type_time": mt5.ORDER_TIME_GTC,
                "type_filling": mt5.ORDER_FILLING_IOC,
            }
            
            result = mt5.order_send(request)
            
            if result.retcode != mt5.TRADE_RETCODE_DONE:
                logger.error(f"Failed to close position: {result.retcode}")
                return False
            
            logger.info(f"Position {ticket} closed successfully")
            return True
            
        except Exception as e:
            logger.error(f"Error closing position: {e}")
            return False
    
    def get_account_balance(self) -> float:
        """Get account balance"""
        if not self.connected or not self.account_info:
            return 0.0
        
        return self.account_info.balance
