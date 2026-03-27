import MetaTrader5 as mt5
from typing import Dict, Optional, List
from loguru import logger
from datetime import datetime
from .mt5_connector import MT5Connector
from .risk_manager import RiskManager

class TradingEngine:
    """Main trading engine that executes trades"""
    
    def __init__(self, mt5_connector: MT5Connector, risk_manager: RiskManager):
        self.mt5 = mt5_connector
        self.risk_manager = risk_manager
        self.auto_trading_enabled = False
        self.last_signal = None
        self.trade_history = []
    
    def enable_auto_trading(self):
        """Enable automatic trading"""
        self.auto_trading_enabled = True
        logger.info("Auto trading enabled")
    
    def disable_auto_trading(self):
        """Disable automatic trading"""
        self.auto_trading_enabled = False
        logger.info("Auto trading disabled")
    
    def execute_signal(self, signal: Dict) -> Optional[Dict]:
        """Execute a trading signal"""
        try:
            if not signal or signal.get('action') == 'HOLD':
                return None
            
            # Validate signal with AI first (if implemented)
            if not signal.get('ai_approved', True):
                logger.info(f"Signal rejected by AI: {signal.get('ai_reason', 'No reason')}")
                return None
            
            symbol = signal['symbol']
            action = signal['action']
            entry_price = signal['entry_price']
            stop_loss = signal['stop_loss']
            take_profit = signal['take_profit']
            
            # Get current market data
            symbol_info = self.mt5.get_symbol_info(symbol)
            if not symbol_info:
                logger.error(f"Cannot get symbol info for {symbol}")
                return None
            
            # Calculate position size using risk manager
            balance = self.mt5.get_account_balance()
            lot_size = self.risk_manager.calculate_lot_size(
                balance=balance,
                entry_price=entry_price,
                stop_loss=stop_loss,
                symbol_info=symbol_info
            )
            
            if lot_size <= 0:
                logger.error("Invalid lot size calculated")
                return None
            
            # Determine order type
            if action == 'BUY':
                order_type = mt5.ORDER_TYPE_BUY
                # For buy orders, use ask price
                execution_price = symbol_info['ask']
            else:  # SELL
                order_type = mt5.ORDER_TYPE_SELL
                # For sell orders, use bid price
                execution_price = symbol_info['bid']
            
            # Place the order
            trade_result = self.mt5.place_order(
                symbol=symbol,
                order_type=order_type,
                volume=lot_size,
                price=execution_price,
                sl=stop_loss,
                tp=take_profit,
                comment=f"AI Bot - {action}"
            )
            
            if trade_result:
                # Record the trade
                trade_record = {
                    'timestamp': datetime.now(),
                    'signal': signal,
                    'execution': trade_result,
                    'status': 'EXECUTED'
                }
                self.trade_history.append(trade_record)
                
                logger.info(f"Trade executed: {action} {symbol} @ {execution_price}")
                return trade_result
            else:
                logger.error("Failed to execute trade")
                return None
                
        except Exception as e:
            logger.error(f"Error executing signal: {e}")
            return None
    
    def process_signal(self, signal: Dict) -> Dict:
        """Process a new trading signal"""
        self.last_signal = signal
        
        # Always store the signal for UI display
        result = {
            'signal': signal,
            'executed': False,
            'auto_trading_enabled': self.auto_trading_enabled,
            'timestamp': datetime.now()
        }
        
        # Execute if auto trading is enabled
        if self.auto_trading_enabled and signal.get('action') != 'HOLD':
            execution_result = self.execute_signal(signal)
            if execution_result:
                result['executed'] = True
                result['execution_details'] = execution_result
        
        return result
    
    def get_current_positions(self) -> List[Dict]:
        """Get current open positions"""
        return self.mt5.get_positions()
    
    def close_all_positions(self) -> bool:
        """Close all open positions"""
        try:
            positions = self.get_current_positions()
            success = True
            
            for position in positions:
                if not self.mt5.close_position(position['ticket']):
                    success = False
            
            return success
            
        except Exception as e:
            logger.error(f"Error closing all positions: {e}")
            return False
    
    def get_trade_history(self, limit: int = 100) -> List[Dict]:
        """Get trade history"""
        return self.trade_history[-limit:] if self.trade_history else []
    
    def get_status(self) -> Dict:
        """Get current trading engine status"""
        positions = self.get_current_positions()
        
        return {
            'auto_trading_enabled': self.auto_trading_enabled,
            'last_signal': self.last_signal,
            'open_positions_count': len(positions),
            'total_trades': len(self.trade_history),
            'mt5_connected': self.mt5.connected,
            'account_balance': self.mt5.get_account_balance()
        }
