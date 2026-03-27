import pandas as pd
import pandas_ta as ta
import numpy as np
from typing import Dict, Optional, List, Tuple
from loguru import logger
import MetaTrader5 as mt5

class TradingStrategy:
    """Technical analysis strategy for forex trading"""
    
    def __init__(self):
        self.indicators = {}
        self.timeframes = [
            mt5.TIMEFRAME_M15,  # 15 minutes
            mt5.TIMEFRAME_H1,   # 1 hour
            mt5.TIMEFRAME_H4    # 4 hours
        ]
    
    def calculate_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate all technical indicators"""
        try:
            # RSI (14)
            df['rsi_14'] = ta.rsi(df['close'], length=14)
            
            # EMAs
            df['ema_50'] = ta.ema(df['close'], length=50)
            df['ema_200'] = ta.ema(df['close'], length=200)
            
            # MACD
            macd = ta.macd(df['close'], fast=12, slow=26, signal=9)
            if macd is not None:
                df['macd'] = macd['MACD_12_26_9']
                df['macd_signal'] = macd['MACDs_12_26_9']
                df['macd_histogram'] = macd['MACDh_12_26_9']
            
            # ATR (14)
            df['atr_14'] = ta.atr(df['high'], df['low'], df['close'], length=14)
            
            # Bollinger Bands
            bb = ta.bbands(df['close'], length=20, std=2)
            if bb is not None:
                df['bb_upper'] = bb['BBU_20_2.0']
                df['bb_middle'] = bb['BBM_20_2.0']
                df['bb_lower'] = bb['BBL_20_2.0']
            
            # Stochastic
            stoch = ta.stoch(df['high'], df['low'], df['close'], k=14, d=3)
            if stoch is not None:
                df['stoch_k'] = stoch['STOCHk_14_3_3']
                df['stoch_d'] = stoch['STOCHd_14_3_3']
            
            # ADX (trend strength)
            adx = ta.adx(df['high'], df['low'], df['close'], length=14)
            if adx is not None:
                df['adx'] = adx['ADX_14']
                df['di_plus'] = adx['DMP_14']
                df['di_minus'] = adx['DMN_14']
            
            return df
            
        except Exception as e:
            logger.error(f"Error calculating indicators: {e}")
            return df
    
    def analyze_trend(self, df: pd.DataFrame) -> Dict:
        """Analyze trend direction and strength"""
        try:
            latest = df.iloc[-1]
            prev = df.iloc[-2]
            
            # EMA trend analysis
            ema_trend = "NEUTRAL"
            if latest['ema_50'] > latest['ema_200']:
                if latest['close'] > latest['ema_50']:
                    ema_trend = "BULLISH"
                else:
                    ema_trend = "WEAK_BULLISH"
            elif latest['ema_50'] < latest['ema_200']:
                if latest['close'] < latest['ema_50']:
                    ema_trend = "BEARISH"
                else:
                    ema_trend = "WEAK_BEARISH"
            
            # MACD analysis
            macd_signal = "NEUTRAL"
            if pd.notna(latest['macd']) and pd.notna(latest['macd_signal']):
                if latest['macd'] > latest['macd_signal'] and prev['macd'] <= prev['macd_signal']:
                    macd_signal = "BULLISH_CROSS"
                elif latest['macd'] < latest['macd_signal'] and prev['macd'] >= prev['macd_signal']:
                    macd_signal = "BEARISH_CROSS"
                elif latest['macd'] > latest['macd_signal']:
                    macd_signal = "BULLISH"
                else:
                    macd_signal = "BEARISH"
            
            # ADX trend strength
            trend_strength = "WEAK"
            if pd.notna(latest['adx']):
                if latest['adx'] > 25:
                    trend_strength = "STRONG"
                elif latest['adx'] > 20:
                    trend_strength = "MODERATE"
            
            return {
                'ema_trend': ema_trend,
                'macd_signal': macd_signal,
                'trend_strength': trend_strength,
                'price_above_ema50': latest['close'] > latest['ema_50'],
                'price_above_ema200': latest['close'] > latest['ema_200'],
                'ema50_above_ema200': latest['ema_50'] > latest['ema_200']
            }
            
        except Exception as e:
            logger.error(f"Error analyzing trend: {e}")
            return {}
    
    def identify_pullback(self, df: pd.DataFrame, trend: str) -> Dict:
        """Identify pullback opportunities"""
        try:
            latest = df.iloc[-1]
            prev = df.iloc[-2]
            
            pullback = {
                'is_pullback': False,
                'type': None,
                'strength': 0
            }
            
            if trend == "BULLISH":
                # Check for bullish pullback (price dips but stays above key levels)
                if (latest['close'] < prev['close'] and 
                    latest['close'] > latest['ema_50'] and
                    latest['rsi_14'] < 70 and latest['rsi_14'] > 30):
                    
                    pullback['is_pullback'] = True
                    pullback['type'] = 'BULLISH_PULLBACK'
                    
                    # Calculate pullback strength
                    if latest['rsi_14'] < 40:
                        pullback['strength'] = 'STRONG'
                    elif latest['rsi_14'] < 50:
                        pullback['strength'] = 'MODERATE'
                    else:
                        pullback['strength'] = 'WEAK'
            
            elif trend == "BEARISH":
                # Check for bearish pullback (price rallies but stays below key levels)
                if (latest['close'] > prev['close'] and 
                    latest['close'] < latest['ema_50'] and
                    latest['rsi_14'] > 30 and latest['rsi_14'] < 70):
                    
                    pullback['is_pullback'] = True
                    pullback['type'] = 'BEARISH_PULLBACK'
                    
                    # Calculate pullback strength
                    if latest['rsi_14'] > 60:
                        pullback['strength'] = 'STRONG'
                    elif latest['rsi_14'] > 50:
                        pullback['strength'] = 'MODERATE'
                    else:
                        pullback['strength'] = 'WEAK'
            
            return pullback
            
        except Exception as e:
            logger.error(f"Error identifying pullback: {e}")
            return {'is_pullback': False}
    
    def generate_signal(self, df: pd.DataFrame, symbol_info: Dict) -> Dict:
        """Generate trading signal based on technical analysis"""
        try:
            if len(df) < 200:  # Need enough data for indicators
                return {
                    'action': 'HOLD',
                    'confidence': 0,
                    'reason': 'Insufficient data for analysis'
                }
            
            # Calculate indicators
            df = self.calculate_indicators(df)
            
            # Analyze trend
            trend_analysis = self.analyze_trend(df)
            
            # Identify pullbacks
            pullback = self.identify_pullback(df, trend_analysis['ema_trend'])
            
            # Get latest values
            latest = df.iloc[-1]
            prev = df.iloc[-2]
            
            # Initialize signal
            signal = {
                'action': 'HOLD',
                'confidence': 0,
                'entry_price': symbol_info['ask'] if trend_analysis['ema_trend'] == 'BULLISH' else symbol_info['bid'],
                'stop_loss': None,
                'take_profit': None,
                'risk_reward_ratio': 0,
                'reason': '',
                'indicators': {
                    'rsi': latest['rsi_14'] if pd.notna(latest['rsi_14']) else None,
                    'macd': latest['macd'] if pd.notna(latest['macd']) else None,
                    'atr': latest['atr_14'] if pd.notna(latest['atr_14']) else None,
                    'ema_50': latest['ema_50'],
                    'ema_200': latest['ema_200'],
                    'adx': latest['adx'] if pd.notna(latest['adx']) else None
                },
                'trend_analysis': trend_analysis,
                'pullback': pullback
            }
            
            # Generate trading logic
            confidence_score = 0
            reasons = []
            
            # Bullish conditions
            if (trend_analysis['ema_trend'] == 'BULLISH' and 
                pullback['is_pullback'] and 
                pullback['type'] == 'BULLISH_PULLBACK' and
                latest['rsi_14'] < 60 and
                latest['rsi_14'] > 30 and
                trend_analysis['trend_strength'] in ['MODERATE', 'STRONG']):
                
                signal['action'] = 'BUY'
                confidence_score += 40
                reasons.append("Bullish trend with pullback entry")
                
                # Additional confirmations
                if trend_analysis['macd_signal'] in ['BULLISH', 'BULLISH_CROSS']:
                    confidence_score += 20
                    reasons.append("MACD confirmation")
                
                if latest['adx'] > 25:
                    confidence_score += 15
                    reasons.append("Strong trend (ADX)")
                
                if latest['rsi_14'] < 40:
                    confidence_score += 15
                    reasons.append("Oversold pullback")
                
                # Stochastic confirmation
                if pd.notna(latest['stoch_k']) and latest['stoch_k'] < 20:
                    confidence_score += 10
                    reasons.append("Stochastic oversold")
            
            # Bearish conditions
            elif (trend_analysis['ema_trend'] == 'BEARISH' and 
                  pullback['is_pullback'] and 
                  pullback['type'] == 'BEARISH_PULLBACK' and
                  latest['rsi_14'] > 40 and
                  latest['rsi_14'] < 70 and
                  trend_analysis['trend_strength'] in ['MODERATE', 'STRONG']):
                
                signal['action'] = 'SELL'
                confidence_score += 40
                reasons.append("Bearish trend with pullback entry")
                
                # Additional confirmations
                if trend_analysis['macd_signal'] in ['BEARISH', 'BEARISH_CROSS']:
                    confidence_score += 20
                    reasons.append("MACD confirmation")
                
                if latest['adx'] > 25:
                    confidence_score += 15
                    reasons.append("Strong trend (ADX)")
                
                if latest['rsi_14'] > 60:
                    confidence_score += 15
                    reasons.append("Overbought pullback")
                
                # Stochastic confirmation
                if pd.notna(latest['stoch_k']) and latest['stoch_k'] > 80:
                    confidence_score += 10
                    reasons.append("Stochastic overbought")
            
            # Calculate stop loss and take profit if we have a signal
            if signal['action'] in ['BUY', 'SELL']:
                atr = latest['atr_14'] if pd.notna(latest['atr_14']) else symbol_info['spread'] * 2
                
                if signal['action'] == 'BUY':
                    signal['stop_loss'] = latest['close'] - (atr * 2)
                    signal['take_profit'] = latest['close'] + (atr * 3)
                else:  # SELL
                    signal['stop_loss'] = latest['close'] + (atr * 2)
                    signal['take_profit'] = latest['close'] - (atr * 3)
                
                # Calculate risk/reward ratio
                risk = abs(signal['entry_price'] - signal['stop_loss'])
                reward = abs(signal['take_profit'] - signal['entry_price'])
                signal['risk_reward_ratio'] = reward / risk if risk > 0 else 0
                
                # Adjust confidence based on R/R ratio
                if signal['risk_reward_ratio'] >= 2.0:
                    confidence_score += 10
                    reasons.append("Good risk/reward ratio")
                elif signal['risk_reward_ratio'] < 1.0:
                    confidence_score -= 20
                    reasons.append("Poor risk/reward ratio")
            
            signal['confidence'] = min(100, max(0, confidence_score))
            signal['reason'] = "; ".join(reasons) if reasons else "No clear trading opportunity"
            
            return signal
            
        except Exception as e:
            logger.error(f"Error generating signal: {e}")
            return {
                'action': 'HOLD',
                'confidence': 0,
                'reason': f'Error generating signal: {str(e)}'
            }
    
    def multi_timeframe_analysis(self, symbol: str, mt5_connector, timeframes: List = None) -> Dict:
        """Perform multi-timeframe analysis"""
        try:
            if timeframes is None:
                timeframes = self.timeframes
            
            mtf_signals = {}
            
            for tf in timeframes:
                # Get data for this timeframe
                df = mt5_connector.get_candles(symbol, tf, 200)
                if df is not None and len(df) > 0:
                    symbol_info = mt5_connector.get_symbol_info(symbol)
                    if symbol_info:
                        signal = self.generate_signal(df, symbol_info)
                        mtf_signals[tf] = signal
                else:
                    mtf_signals[tf] = {'action': 'HOLD', 'confidence': 0, 'reason': 'No data'}
            
            # Combine signals from different timeframes
            return self._combine_mtf_signals(mtf_signals)
            
        except Exception as e:
            logger.error(f"Error in multi-timeframe analysis: {e}")
            return {
                'action': 'HOLD',
                'confidence': 0,
                'reason': f'MTF analysis error: {str(e)}'
            }
    
    def _combine_mtf_signals(self, mtf_signals: Dict) -> Dict:
        """Combine signals from multiple timeframes"""
        try:
            # Weight different timeframes
            weights = {
                mt5.TIMEFRAME_M15: 0.2,
                mt5.TIMEFRAME_H1: 0.3,
                mt5.TIMEFRAME_H4: 0.5
            }
            
            buy_score = 0
            sell_score = 0
            
            for tf, signal in mtf_signals.items():
                weight = weights.get(tf, 0.1)
                
                if signal['action'] == 'BUY':
                    buy_score += signal['confidence'] * weight
                elif signal['action'] == 'SELL':
                    sell_score += signal['confidence'] * weight
            
            # Determine final signal
            if buy_score > sell_score and buy_score > 30:
                final_action = 'BUY'
                final_confidence = min(100, buy_score)
            elif sell_score > buy_score and sell_score > 30:
                final_action = 'SELL'
                final_confidence = min(100, sell_score)
            else:
                final_action = 'HOLD'
                final_confidence = 0
            
            return {
                'action': final_action,
                'confidence': final_confidence,
                'mtf_signals': mtf_signals,
                'buy_score': buy_score,
                'sell_score': sell_score,
                'reason': f"Multi-timeframe analysis: {final_action} with {final_confidence:.1f}% confidence"
            }
            
        except Exception as e:
            logger.error(f"Error combining MTF signals: {e}")
            return {
                'action': 'HOLD',
                'confidence': 0,
                'reason': f'Error combining signals: {str(e)}'
            }
