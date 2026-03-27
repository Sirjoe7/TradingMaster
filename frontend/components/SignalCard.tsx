import { Signal } from '../types/trading';
import { RefreshCw, TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface SignalCardProps {
  signal: Signal | null;
  onRefresh: () => void;
}

export default function SignalCard({ signal, onRefresh }: SignalCardProps) {
  if (!signal) {
    return (
      <div className="card">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Trading Signal</h3>
          <button
            onClick={onRefresh}
            className="p-2 hover:bg-slate-700 rounded-lg transition-colors"
          >
            <RefreshCw className="w-4 h-4" />
          </button>
        </div>
        <div className="text-center py-8 text-gray-400">
          No signal available
        </div>
      </div>
    );
  }

  const getSignalColor = () => {
    switch (signal.action) {
      case 'BUY':
        return 'text-green-400';
      case 'SELL':
        return 'text-red-400';
      default:
        return 'text-gray-400';
    }
  };

  const getSignalIcon = () => {
    switch (signal.action) {
      case 'BUY':
        return <TrendingUp className="w-6 h-6" />;
      case 'SELL':
        return <TrendingDown className="w-6 h-6" />;
      default:
        return <Minus className="w-6 h-6" />;
    }
  };

  const getConfidenceColor = () => {
    if (signal.confidence >= 70) return 'text-green-400';
    if (signal.confidence >= 40) return 'text-yellow-400';
    return 'text-red-400';
  };

  return (
    <div className="card">
      <div className="flex items-center justify-between mb-4">
        <h3 className="text-lg font-semibold">Trading Signal</h3>
        <button
          onClick={onRefresh}
          className="p-2 hover:bg-slate-700 rounded-lg transition-colors"
        >
          <RefreshCw className="w-4 h-4" />
        </button>
      </div>

      <div className="space-y-4">
        {/* Signal Action */}
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className={getSignalColor()}>
              {getSignalIcon()}
            </div>
            <div>
              <p className="text-sm text-gray-400">Signal</p>
              <p className={`text-xl font-bold ${getSignalColor()}`}>
                {signal.action}
              </p>
            </div>
          </div>
          <div className="text-right">
            <p className="text-sm text-gray-400">Confidence</p>
            <p className={`text-lg font-semibold ${getConfidenceColor()}`}>
              {signal.confidence}%
            </p>
          </div>
        </div>

        {/* Symbol */}
        <div className="flex justify-between">
          <span className="text-gray-400">Symbol:</span>
          <span className="font-medium">{signal.symbol}</span>
        </div>

        {/* Entry Price */}
        <div className="flex justify-between">
          <span className="text-gray-400">Entry Price:</span>
          <span className="font-medium">{signal.entry_price.toFixed(5)}</span>
        </div>

        {/* Stop Loss & Take Profit */}
        {signal.action !== 'HOLD' && signal.stop_loss && signal.take_profit && (
          <div className="grid grid-cols-2 gap-4">
            <div>
              <p className="text-sm text-gray-400">Stop Loss</p>
              <p className="font-medium text-red-400">
                {signal.stop_loss.toFixed(5)}
              </p>
            </div>
            <div>
              <p className="text-sm text-gray-400">Take Profit</p>
              <p className="font-medium text-green-400">
                {signal.take_profit.toFixed(5)}
              </p>
            </div>
          </div>
        )}

        {/* Risk/Reward Ratio */}
        {signal.risk_reward_ratio > 0 && (
          <div className="flex justify-between">
            <span className="text-gray-400">Risk/Reward:</span>
            <span className={`font-medium ${
              signal.risk_reward_ratio >= 2 ? 'text-green-400' : 
              signal.risk_reward_ratio >= 1 ? 'text-yellow-400' : 'text-red-400'
            }`}>
              1:{signal.risk_reward_ratio.toFixed(2)}
            </span>
          </div>
        )}

        {/* AI Validation */}
        {signal.ai_validation && (
          <div className="border-t border-slate-700 pt-3">
            <div className="flex items-center justify-between mb-2">
              <span className="text-sm text-gray-400">AI Validation</span>
              <span className={`badge ${
                signal.ai_validation.approved ? 'badge-success' : 'badge-danger'
              }`}>
                {signal.ai_validation.approved ? 'Approved' : 'Rejected'}
              </span>
            </div>
            {signal.ai_validation.reason && (
              <p className="text-xs text-gray-400">{signal.ai_validation.reason}</p>
            )}
          </div>
        )}

        {/* Reason */}
        <div className="border-t border-slate-700 pt-3">
          <p className="text-sm text-gray-400 mb-1">Reason:</p>
          <p className="text-xs text-gray-300">{signal.reason}</p>
        </div>

        {/* Timestamp */}
        <div className="text-xs text-gray-500 text-right">
          {new Date(signal.timestamp).toLocaleString()}
        </div>
      </div>
    </div>
  );
}
