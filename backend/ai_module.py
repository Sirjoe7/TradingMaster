import httpx
import json
from typing import Dict, Optional
from loguru import logger
import os
from dotenv import load_dotenv

load_dotenv()

class AIValidator:
    """AI-based trade validation using Claude API"""
    
    def __init__(self):
        self.api_key = os.getenv('CLAUDE_API_KEY')
        self.base_url = "https://api.anthropic.com/v1/messages"
        self.model = "claude-3-sonnet-20240229"
        
        if not self.api_key:
            logger.warning("Claude API key not found. AI validation will be disabled.")
    
    async def validate_trade(self, signal: Dict, market_data: Dict, 
                           recent_history: list = None) -> Dict:
        """Validate trading signal using AI"""
        try:
            if not self.api_key:
                # Return default validation if no API key
                return {
                    'approved': True,
                    'confidence': 70,
                    'reason': 'AI validation disabled - auto-approved',
                    'ai_enabled': False
                }
            
            # Prepare the prompt for Claude
            prompt = self._build_validation_prompt(signal, market_data, recent_history)
            
            # Call Claude API
            headers = {
                "x-api-key": self.api_key,
                "content-type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            payload = {
                "model": self.model,
                "max_tokens": 1000,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.base_url,
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    ai_response = result['content'][0]['text']
                    
                    # Parse AI response
                    validation = self._parse_ai_response(ai_response)
                    validation['ai_enabled'] = True
                    validation['raw_response'] = ai_response
                    
                    return validation
                else:
                    logger.error(f"Claude API error: {response.status_code} - {response.text}")
                    return {
                        'approved': True,
                        'confidence': 50,
                        'reason': f'AI API error - auto-approved: {response.status_code}',
                        'ai_enabled': False
                    }
                    
        except Exception as e:
            logger.error(f"Error in AI validation: {e}")
            return {
                'approved': True,
                'confidence': 50,
                'reason': f'AI validation error - auto-approved: {str(e)}',
                'ai_enabled': False
            }
    
    def _build_validation_prompt(self, signal: Dict, market_data: Dict, 
                                recent_history: list = None) -> str:
        """Build the validation prompt for Claude"""
        
        prompt = f"""You are an expert forex trading analyst. Analyze this trading signal and provide validation.

TRADING SIGNAL:
- Action: {signal.get('action', 'UNKNOWN')}
- Symbol: {signal.get('symbol', 'UNKNOWN')}
- Entry Price: {signal.get('entry_price', 0)}
- Stop Loss: {signal.get('stop_loss', 0)}
- Take Profit: {signal.get('take_profit', 0)}
- Risk/Reward Ratio: {signal.get('risk_reward_ratio', 0):.2f}
- Confidence: {signal.get('confidence', 0)}%

TECHNICAL INDICATORS:
- RSI: {signal.get('indicators', {}).get('rsi', 'N/A')}
- MACD: {signal.get('indicators', {}).get('macd', 'N/A')}
- ATR: {signal.get('indicators', {}).get('atr', 'N/A')}
- EMA 50: {signal.get('indicators', {}).get('ema_50', 'N/A')}
- EMA 200: {signal.get('indicators', {}).get('ema_200', 'N/A')}
- ADX: {signal.get('indicators', {}).get('adx', 'N/A')}

TREND ANALYSIS:
- EMA Trend: {signal.get('trend_analysis', {}).get('ema_trend', 'N/A')}
- MACD Signal: {signal.get('trend_analysis', {}).get('macd_signal', 'N/A')}
- Trend Strength: {signal.get('trend_analysis', {}).get('trend_strength', 'N/A')}

PULLBACK ANALYSIS:
- Is Pullback: {signal.get('pullback', {}).get('is_pullback', False)}
- Pullback Type: {signal.get('pullback', {}).get('type', 'N/A')}
- Pullback Strength: {signal.get('pullback', {}).get('strength', 'N/A')}

MARKET CONDITIONS:
- Current Bid: {market_data.get('bid', 0)}
- Current Ask: {market_data.get('ask', 0)}
- Spread: {market_data.get('spread', 0)} points
"""

        if recent_history:
            prompt += f"\nRECENT TRADE HISTORY:\n"
            for i, trade in enumerate(recent_history[-5:]):  # Last 5 trades
                prompt += f"- Trade {i+1}: {trade.get('action', 'UNKNOWN')} - {trade.get('status', 'UNKNOWN')} - P&L: {trade.get('profit', 0)}\n"

        prompt += """

ANALYSIS INSTRUCTIONS:
1. Evaluate the technical setup and risk/reward ratio
2. Consider market conditions and spread
3. Analyze if the signal aligns with good trading practices
4. Look for potential risks or red flags
5. Consider recent performance if available

RESPONSE FORMAT (JSON only):
{
    "approved": true/false,
    "confidence": 0-100,
    "reason": "Detailed explanation of your decision",
    "risk_factors": ["List any concerns"],
    "strengths": ["List any positive factors"],
    "recommendation": "APPROVE/REJECT/CAUTION"
}

Provide only the JSON response, no additional text.
"""
        return prompt
    
    def _parse_ai_response(self, ai_response: str) -> Dict:
        """Parse Claude's response into structured format"""
        try:
            # Extract JSON from response
            start = ai_response.find('{')
            end = ai_response.rfind('}') + 1
            
            if start != -1 and end != -1:
                json_str = ai_response[start:end]
                validation = json.loads(json_str)
                
                # Ensure required fields exist
                return {
                    'approved': validation.get('approved', True),
                    'confidence': validation.get('confidence', 50),
                    'reason': validation.get('reason', 'No specific reason provided'),
                    'risk_factors': validation.get('risk_factors', []),
                    'strengths': validation.get('strengths', []),
                    'recommendation': validation.get('recommendation', 'CAUTION')
                }
            else:
                logger.error("Could not extract JSON from AI response")
                return {
                    'approved': True,
                    'confidence': 50,
                    'reason': 'Could not parse AI response - auto-approved',
                    'risk_factors': [],
                    'strengths': []
                }
                
        except json.JSONDecodeError as e:
            logger.error(f"Error parsing AI JSON response: {e}")
            return {
                'approved': True,
                'confidence': 50,
                'reason': f'JSON parsing error - auto-approved: {str(e)}',
                'risk_factors': [],
                'strengths': []
            }
        except Exception as e:
            logger.error(f"Error processing AI response: {e}")
            return {
                'approved': True,
                'confidence': 50,
                'reason': f'Processing error - auto-approved: {str(e)}',
                'risk_factors': [],
                'strengths': []
            }
    
    async def get_market_insights(self, symbol: str, market_data: Dict, 
                                recent_signals: list = None) -> Dict:
        """Get general market insights from AI"""
        try:
            if not self.api_key:
                return {
                    'insights': 'AI analysis disabled',
                    'market_sentiment': 'NEUTRAL',
                    'recommendations': []
                }
            
            prompt = f"""Analyze the current market conditions for {symbol}.

CURRENT MARKET DATA:
- Bid: {market_data.get('bid', 0)}
- Ask: {market_data.get('ask', 0)}
- Spread: {market_data.get('spread', 0)} points

RECENT SIGNALS:
{json.dumps(recent_signals[-3:] if recent_signals else [], indent=2)}

Provide a brief market analysis including:
1. Current market sentiment
2. Key technical observations
3. Trading recommendations
4. Risk considerations

Respond in JSON format:
{
    "market_sentiment": "BULLISH/BEARISH/NEUTRAL",
    "insights": "Brief market analysis",
    "recommendations": ["List of recommendations"],
    "risk_level": "LOW/MEDIUM/HIGH"
}
"""
            
            headers = {
                "x-api-key": self.api_key,
                "content-type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            payload = {
                "model": self.model,
                "max_tokens": 500,
                "messages": [
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            }
            
            async with httpx.AsyncClient(timeout=30.0) as client:
                response = await client.post(
                    self.base_url,
                    headers=headers,
                    json=payload
                )
                
                if response.status_code == 200:
                    result = response.json()
                    ai_response = result['content'][0]['text']
                    
                    # Parse JSON response
                    start = ai_response.find('{')
                    end = ai_response.rfind('}') + 1
                    
                    if start != -1 and end != -1:
                        json_str = ai_response[start:end]
                        return json.loads(json_str)
                
                return {
                    'insights': 'Could not get AI insights',
                    'market_sentiment': 'NEUTRAL',
                    'recommendations': [],
                    'risk_level': 'MEDIUM'
                }
                
        except Exception as e:
            logger.error(f"Error getting market insights: {e}")
            return {
                'insights': f'Error getting insights: {str(e)}',
                'market_sentiment': 'NEUTRAL',
                'recommendations': [],
                'risk_level': 'MEDIUM'
            }
