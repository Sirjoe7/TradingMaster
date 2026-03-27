import math
from typing import Dict, Optional
from loguru import logger
import os
from dotenv import load_dotenv

load_dotenv()

class RiskManager:
    """Handles risk management calculations"""
    
    def __init__(self):
        self.risk_per_trade = float(os.getenv('RISK_PER_TRADE', 0.02))  # Default 2%
        self.default_lot_size = float(os.getenv('DEFAULT_LOT_SIZE', 0.01))
        self.max_spread_points = int(os.getenv('MAX_SPREAD_POINTS', 20))
    
    def calculate_lot_size(self, balance: float, entry_price: float, 
                          stop_loss: float, symbol_info: Dict) -> float:
        """Calculate optimal lot size based on risk"""
        try:
            # Calculate risk amount in account currency
            risk_amount = balance * self.risk_per_trade
            
            # Calculate pip value
            pip_value = self._calculate_pip_value(symbol_info)
            
            # Calculate stop loss in pips
            sl_pips = abs(entry_price - stop_loss) / symbol_info['point']
            
            if sl_pips == 0:
                logger.warning("Stop loss is at entry price, using default lot size")
                return self.default_lot_size
            
            # Calculate lot size based on risk
            lot_size = risk_amount / (sl_pips * pip_value)
            
            # Round to valid lot size
            lot_size = self._round_lot_size(lot_size, symbol_info)
            
            # Validate against symbol limits
            lot_size = max(symbol_info['volume_min'], 
                          min(lot_size, symbol_info['volume_max']))
            
            logger.info(f"Calculated lot size: {lot_size} (Risk: ${risk_amount:.2f}, SL: {sl_pips:.1f} pips)")
            return lot_size
            
        except Exception as e:
            logger.error(f"Error calculating lot size: {e}")
            return self.default_lot_size
    
    def _calculate_pip_value(self, symbol_info: Dict) -> float:
        """Calculate pip value for the symbol"""
        try:
            # Standard lot size in forex
            contract_size = symbol_info.get('trade_contract_size', 100000)
            point = symbol_info['point']
            
            # For most forex pairs, 1 pip = 10 points
            pip_value = contract_size * point * 10
            
            return pip_value
            
        except Exception as e:
            logger.error(f"Error calculating pip value: {e}")
            return 10.0  # Default pip value
    
    def _round_lot_size(self, lot_size: float, symbol_info: Dict) -> float:
        """Round lot size to symbol's step size"""
        try:
            step = symbol_info['volume_step']
            rounded = round(lot_size / step) * step
            return rounded
            
        except Exception as e:
            logger.error(f"Error rounding lot size: {e}")
            return round(lot_size, 2)
    
    def validate_spread(self, symbol_info: Dict) -> bool:
        """Check if spread is acceptable for trading"""
        try:
            spread = symbol_info['spread']
            return spread <= self.max_spread_points
            
        except Exception as e:
            logger.error(f"Error validating spread: {e}")
            return False
    
    def calculate_risk_reward_ratio(self, entry_price: float, stop_loss: float, 
                                   take_profit: float) -> float:
        """Calculate risk/reward ratio"""
        try:
            risk = abs(entry_price - stop_loss)
            reward = abs(take_profit - entry_price)
            
            if risk == 0:
                return 0.0
            
            return reward / risk
            
        except Exception as e:
            logger.error(f"Error calculating risk/reward ratio: {e}")
            return 0.0
    
    def validate_trade_setup(self, signal: Dict, symbol_info: Dict) -> Dict:
        """Validate if trade setup meets risk criteria"""
        try:
            validation_result = {
                'valid': True,
                'warnings': [],
                'errors': []
            }
            
            # Check spread
            if not self.validate_spread(symbol_info):
                validation_result['valid'] = False
                validation_result['errors'].append(
                    f"Spread too high: {symbol_info['spread']} points"
                )
            
            # Check risk/reward ratio
            if 'stop_loss' in signal and 'take_profit' in signal:
                rr_ratio = self.calculate_risk_reward_ratio(
                    signal['entry_price'],
                    signal['stop_loss'],
                    signal['take_profit']
                )
                
                if rr_ratio < 1.0:
                    validation_result['warnings'].append(
                        f"Low risk/reward ratio: {rr_ratio:.2f}"
                    )
                
                validation_result['risk_reward_ratio'] = rr_ratio
            
            # Check if stop loss and take profit are reasonable
            if 'stop_loss' in signal and 'take_profit' in signal:
                entry = signal['entry_price']
                sl = signal['stop_loss']
                tp = signal['take_profit']
                
                # For BUY orders
                if signal.get('action') == 'BUY':
                    if sl >= entry:
                        validation_result['valid'] = False
                        validation_result['errors'].append("Buy order stop loss must be below entry")
                    
                    if tp <= entry:
                        validation_result['valid'] = False
                        validation_result['errors'].append("Buy order take profit must be above entry")
                
                # For SELL orders
                elif signal.get('action') == 'SELL':
                    if sl <= entry:
                        validation_result['valid'] = False
                        validation_result['errors'].append("Sell order stop loss must be above entry")
                    
                    if tp >= entry:
                        validation_result['valid'] = False
                        validation_result['errors'].append("Sell order take profit must be below entry")
            
            return validation_result
            
        except Exception as e:
            logger.error(f"Error validating trade setup: {e}")
            return {
                'valid': False,
                'errors': [str(e)],
                'warnings': []
            }
