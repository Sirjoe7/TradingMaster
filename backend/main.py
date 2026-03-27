from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List, Dict
import asyncio
from datetime import datetime
from loguru import logger
import os

from .mt5_connector import MT5Connector
from .trader import TradingEngine
from .strategy import TradingStrategy
from .risk_manager import RiskManager
from .ai_module import AIValidator

# Initialize FastAPI app
app = FastAPI(
    title="Forex Auto-Trading Bot",
    description="AI-powered forex trading bot with MT5 integration",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, specify your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Pydantic models
class SignalRequest(BaseModel):
    symbol: str = "EURUSD"
    timeframe: Optional[int] = None  # MT5 timeframe
    use_ai_validation: bool = True

class TradeRequest(BaseModel):
    symbol: str
    action: str  # BUY/SELL
    volume: Optional[float] = None
    entry_price: Optional[float] = None
    stop_loss: Optional[float] = None
    take_profit: Optional[float] = None

class ToggleAutoTradingRequest(BaseModel):
    enabled: bool

class ClosePositionRequest(BaseModel):
    ticket: int

# Global variables
mt5_connector = MT5Connector()
risk_manager = RiskManager()
trading_engine = TradingEngine(mt5_connector, risk_manager)
strategy = TradingStrategy()
ai_validator = AIValidator()

# Background task for signal generation
signal_generation_task = None

@app.on_event("startup")
async def startup_event():
    """Initialize the trading bot"""
    try:
        # Connect to MT5
        if mt5_connector.connect():
            logger.info("MT5 connection established")
        else:
            logger.error("Failed to connect to MT5")
        
        # Start background signal generation
        global signal_generation_task
        signal_generation_task = asyncio.create_task(background_signal_generation())
        
    except Exception as e:
        logger.error(f"Startup error: {e}")

@app.on_event("shutdown")
async def shutdown_event():
    """Cleanup on shutdown"""
    try:
        if signal_generation_task:
            signal_generation_task.cancel()
        
        mt5_connector.disconnect()
        logger.info("Trading bot shutdown complete")
        
    except Exception as e:
        logger.error(f"Shutdown error: {e}")

async def background_signal_generation():
    """Background task to generate signals periodically"""
    while True:
        try:
            if mt5_connector.connected:
                # Generate signal for default symbol
                signal = await generate_signal_internal("EURUSD")
                if signal:
                    # Process the signal (will execute if auto-trading is enabled)
                    trading_engine.process_signal(signal)
            
            # Wait 60 seconds before next signal generation
            await asyncio.sleep(60)
            
        except Exception as e:
            logger.error(f"Background signal generation error: {e}")
            await asyncio.sleep(60)

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {"message": "Forex Auto-Trading Bot API", "status": "running"}

@app.get("/status")
async def get_status():
    """Get bot status"""
    try:
        status = trading_engine.get_status()
        status['timestamp'] = datetime.now().isoformat()
        
        # Add account info
        if mt5_connector.connected:
            status['account'] = {
                'login': mt5_connector.account_info.login if mt5_connector.account_info else None,
                'balance': mt5_connector.get_account_balance(),
                'server': mt5_connector.account_info.server if mt5_connector.account_info else None
            }
        
        return status
        
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/signal")
async def generate_signal(request: SignalRequest):
    """Generate trading signal for a symbol"""
    try:
        signal = await generate_signal_internal(request.symbol, request.timeframe)
        
        if request.use_ai_validation:
            # Get market data
            symbol_info = mt5_connector.get_symbol_info(request.symbol)
            if symbol_info:
                market_data = {
                    'bid': symbol_info['bid'],
                    'ask': symbol_info['ask'],
                    'spread': symbol_info['spread']
                }
                
                # Get recent trade history
                recent_history = trading_engine.get_trade_history(5)
                
                # Validate with AI
                ai_validation = await ai_validator.validate_trade(signal, market_data, recent_history)
                signal['ai_validation'] = ai_validation
                
                # Update signal based on AI validation
                if not ai_validation.get('approved', True):
                    signal['action'] = 'HOLD'
                    signal['ai_rejected'] = True
                    signal['ai_reason'] = ai_validation.get('reason', 'AI rejected trade')
        
        return signal
        
    except Exception as e:
        logger.error(f"Error generating signal: {e}")
        raise HTTPException(status_code=500, detail=str(e))

async def generate_signal_internal(symbol: str, timeframe: Optional[int] = None) -> Dict:
    """Internal signal generation logic"""
    try:
        # Get symbol info
        symbol_info = mt5_connector.get_symbol_info(symbol)
        if not symbol_info:
            raise Exception(f"Could not get symbol info for {symbol}")
        
        # Perform multi-timeframe analysis
        signal = strategy.multi_timeframe_analysis(symbol, mt5_connector)
        
        # Add symbol and market data to signal
        signal['symbol'] = symbol
        signal['market_data'] = {
            'bid': symbol_info['bid'],
            'ask': symbol_info['ask'],
            'spread': symbol_info['spread']
        }
        signal['timestamp'] = datetime.now().isoformat()
        
        # Validate with risk manager
        risk_validation = risk_manager.validate_trade_setup(signal, symbol_info)
        signal['risk_validation'] = risk_validation
        
        # If risk validation fails, set action to HOLD
        if not risk_validation['valid']:
            signal['action'] = 'HOLD'
            signal['risk_rejected'] = True
            signal['risk_reason'] = "; ".join(risk_validation['errors'])
        
        return signal
        
    except Exception as e:
        logger.error(f"Error in internal signal generation: {e}")
        return {
            'symbol': symbol,
            'action': 'HOLD',
            'confidence': 0,
            'reason': f'Error: {str(e)}',
            'timestamp': datetime.now().isoformat()
        }

@app.post("/trade")
async def execute_trade(request: TradeRequest):
    """Execute a manual trade"""
    try:
        if not mt5_connector.connected:
            raise HTTPException(status_code=400, detail="MT5 not connected")
        
        # Get symbol info
        symbol_info = mt5_connector.get_symbol_info(request.symbol)
        if not symbol_info:
            raise HTTPException(status_code=400, detail=f"Symbol {request.symbol} not found")
        
        # Build signal
        signal = {
            'symbol': request.symbol,
            'action': request.action.upper(),
            'entry_price': request.entry_price or (symbol_info['ask'] if request.action.upper() == 'BUY' else symbol_info['bid']),
            'stop_loss': request.stop_loss,
            'take_profit': request.take_profit,
            'confidence': 100  # Manual trade
        }
        
        # Validate with risk manager
        risk_validation = risk_manager.validate_trade_setup(signal, symbol_info)
        if not risk_validation['valid']:
            raise HTTPException(status_code=400, detail=f"Risk validation failed: {'; '.join(risk_validation['errors'])}")
        
        # Execute trade
        result = trading_engine.execute_signal(signal)
        
        if result:
            return {
                "success": True,
                "message": "Trade executed successfully",
                "trade_details": result
            }
        else:
            raise HTTPException(status_code=500, detail="Failed to execute trade")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error executing trade: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/toggle-auto-trading")
async def toggle_auto_trading(request: ToggleAutoTradingRequest):
    """Toggle auto trading on/off"""
    try:
        if request.enabled:
            trading_engine.enable_auto_trading()
        else:
            trading_engine.disable_auto_trading()
        
        return {
            "success": True,
            "auto_trading_enabled": trading_engine.auto_trading_enabled,
            "message": f"Auto trading {'enabled' if request.enabled else 'disabled'}"
        }
        
    except Exception as e:
        logger.error(f"Error toggling auto trading: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/positions")
async def get_positions():
    """Get current open positions"""
    try:
        positions = trading_engine.get_current_positions()
        return {
            "positions": positions,
            "count": len(positions)
        }
        
    except Exception as e:
        logger.error(f"Error getting positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/close-position")
async def close_position(request: ClosePositionRequest):
    """Close a specific position"""
    try:
        success = mt5_connector.close_position(request.ticket)
        
        if success:
            return {
                "success": True,
                "message": f"Position {request.ticket} closed successfully"
            }
        else:
            raise HTTPException(status_code=400, detail="Failed to close position")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error closing position: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/close-all-positions")
async def close_all_positions():
    """Close all open positions"""
    try:
        success = trading_engine.close_all_positions()
        
        return {
            "success": success,
            "message": "All positions closed" if success else "Some positions failed to close"
        }
        
    except Exception as e:
        logger.error(f"Error closing all positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/history")
async def get_trade_history(limit: int = 100):
    """Get trade history"""
    try:
        history = trading_engine.get_trade_history(limit)
        return {
            "history": history,
            "count": len(history)
        }
        
    except Exception as e:
        logger.error(f"Error getting trade history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/symbols")
async def get_available_symbols():
    """Get list of available forex symbols"""
    try:
        # Common forex pairs
        symbols = [
            "EURUSD", "GBPUSD", "USDJPY", "USDCHF", "AUDUSD", "USDCAD",
            "NZDUSD", "EURGBP", "EURJPY", "GBPJPY", "EURCHF", "GBPCHF",
            "EURAUD", "EURCAD", "EURNZD", "AUDJPY", "CADJPY", "CHFJPY",
            "NZDJPY", "AUDCHF", "CADCHF", "NZDCHF", "AUDCAD", "NZDCAD"
        ]
        
        # Get symbol info for each
        symbol_info = {}
        for symbol in symbols:
            info = mt5_connector.get_symbol_info(symbol)
            if info:
                symbol_info[symbol] = {
                    'bid': info['bid'],
                    'ask': info['ask'],
                    'spread': info['spread']
                }
        
        return {
            "symbols": symbol_info
        }
        
    except Exception as e:
        logger.error(f"Error getting symbols: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/market-insights/{symbol}")
async def get_market_insights(symbol: str):
    """Get AI market insights for a symbol"""
    try:
        # Get market data
        symbol_info = mt5_connector.get_symbol_info(symbol)
        if not symbol_info:
            raise HTTPException(status_code=404, detail=f"Symbol {symbol} not found")
        
        market_data = {
            'bid': symbol_info['bid'],
            'ask': symbol_info['ask'],
            'spread': symbol_info['spread']
        }
        
        # Get recent signals
        recent_signals = []
        for i in range(5):
            signal = await generate_signal_internal(symbol)
            recent_signals.append(signal)
        
        # Get AI insights
        insights = await ai_validator.get_market_insights(symbol, market_data, recent_signals)
        
        return insights
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting market insights: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    try:
        return {
            "status": "healthy",
            "mt5_connected": mt5_connector.connected,
            "auto_trading_enabled": trading_engine.auto_trading_enabled,
            "timestamp": datetime.now().isoformat()
        }
        
    except Exception as e:
        logger.error(f"Health check error: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "status": "unhealthy",
                "error": str(e),
                "timestamp": datetime.now().isoformat()
            }
        )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
