export interface BotStatus {
  auto_trading_enabled: boolean;
  last_signal: Signal | null;
  open_positions_count: number;
  total_trades: number;
  mt5_connected: boolean;
  account_balance: number;
  account?: {
    login: number;
    balance: number;
    server: string;
  };
  timestamp: string;
}

export interface Signal {
  symbol: string;
  action: 'BUY' | 'SELL' | 'HOLD';
  confidence: number;
  entry_price: number;
  stop_loss?: number;
  take_profit?: number;
  risk_reward_ratio: number;
  reason: string;
  timestamp: string;
  indicators: {
    rsi?: number;
    macd?: number;
    atr?: number;
    ema_50: number;
    ema_200: number;
    adx?: number;
  };
  trend_analysis: {
    ema_trend: string;
    macd_signal: string;
    trend_strength: string;
    price_above_ema50: boolean;
    price_above_ema200: boolean;
    ema50_above_ema200: boolean;
  };
  pullback: {
    is_pullback: boolean;
    type?: string;
    strength?: string;
  };
  market_data?: {
    bid: number;
    ask: number;
    spread: number;
  };
  ai_validation?: {
    approved: boolean;
    confidence: number;
    reason: string;
    risk_factors: string[];
    strengths: string[];
    recommendation: string;
    ai_enabled: boolean;
  };
  risk_validation?: {
    valid: boolean;
    warnings: string[];
    errors: string[];
    risk_reward_ratio?: number;
  };
  ai_rejected?: boolean;
  ai_reason?: string;
  risk_rejected?: boolean;
  risk_reason?: string;
}

export interface Position {
  ticket: number;
  symbol: string;
  type: 'BUY' | 'SELL';
  volume: number;
  price_open: number;
  price_current: number;
  sl?: number;
  tp?: number;
  profit: number;
  time: string;
}

export interface TradeHistory {
  timestamp: string;
  signal: Signal;
  execution?: {
    order_id: number;
    symbol: string;
    type: string;
    volume: number;
    price: number;
    sl: number;
    tp: number;
    profit: number;
    comment: string;
  };
  status: string;
}

export interface MarketInsights {
  market_sentiment: 'BULLISH' | 'BEARISH' | 'NEUTRAL';
  insights: string;
  recommendations: string[];
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH';
}

export interface Symbol {
  [key: string]: {
    bid: number;
    ask: number;
    spread: number;
  };
}
