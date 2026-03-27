import { Signal } from '../types/trading';
import { Play, AlertTriangle } from 'lucide-react';

interface TradePanelProps {
  signal: Signal;
  onExecute: () => void;
}

export default function TradePanel({ signal, onExecute }: TradePanelProps) {
  const getActionColor = () => {
    return signal.action === 'BUY' ? 'text-green-400' : 'text-red-400';
  };

  const getButtonColor = () => {
    return signal.action === 'BUY' ? 'btn-success' : 'btn-danger';
  };

  return (
    <div className="card">
      <div className="card-header">
        <h3 className="text-lg font-semibold flex items-center space-x-2">
          <Play className="w-5 h-5" />
          <span>Execute Trade</span>
        </h3>
      </div>

      <div className="space-y-4">
        {/* Trade Summary */}
        <div className={`p-4 rounded-lg bg-slate-700 border-l-4 ${
          signal.action === 'BUY' ? 'border-green-500' : 'border-red-500'
        }`}>
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm text-gray-400">Action</span>
            <span className={`font-bold text-lg ${getActionColor()}`}>
              {signal.action} {signal.symbol}
            </span>
          </div>
          
          <div className="grid grid-cols-2 gap-4 text-sm">
            <div>
              <span className="text-gray-400">Entry:</span>
              <span className="ml-2 font-medium">{signal.entry_price.toFixed(5)}</span>
            </div>
            <div>
              <span className="text-gray-400">Volume:</span>
              <span className="ml-2 font-medium">Auto</span>
            </div>
          </div>
        </div>

        {/* Risk Warning */}
        {signal.risk_validation && !signal.risk_validation.valid && (
          <div className="flex items-start space-x-2 p-3 bg-red-900/20 border border-red-700 rounded-lg">
            <AlertTriangle className="w-4 h-4 text-red-400 mt-0.5" />
            <div>
              <p className="text-sm text-red-400 font-medium">Risk Warning</p>
              <p className="text-xs text-red-300 mt-1">
                {signal.risk_validation.errors.join(', ')}
              </p>
            </div>
          </div>
        )}

        {/* AI Warning */}
        {signal.ai_validation && !signal.ai_validation.approved && (
          <div className="flex items-start space-x-2 p-3 bg-yellow-900/20 border border-yellow-700 rounded-lg">
            <AlertTriangle className="w-4 h-4 text-yellow-400 mt-0.5" />
            <div>
              <p className="text-sm text-yellow-400 font-medium">AI Warning</p>
              <p className="text-xs text-yellow-300 mt-1">
                {signal.ai_validation.reason}
              </p>
            </div>
          </div>
        )}

        {/* Trade Details */}
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-400">Trade Details</h4>
          
          <div className="grid grid-cols-2 gap-4 text-sm">
            {signal.stop_loss && (
              <div>
                <span className="text-gray-400">Stop Loss:</span>
                <span className="ml-2 font-medium text-red-400">
                  {signal.stop_loss.toFixed(5)}
                </span>
              </div>
            )}
            
            {signal.take_profit && (
              <div>
                <span className="text-gray-400">Take Profit:</span>
                <span className="ml-2 font-medium text-green-400">
                  {signal.take_profit.toFixed(5)}
                </span>
              </div>
            )}
          </div>

          {signal.risk_reward_ratio > 0 && (
            <div className="text-sm">
              <span className="text-gray-400">Risk/Reward Ratio:</span>
              <span className={`ml-2 font-medium ${
                signal.risk_reward_ratio >= 2 ? 'text-green-400' : 
                signal.risk_reward_ratio >= 1 ? 'text-yellow-400' : 'text-red-400'
              }`}>
                1:{signal.risk_reward_ratio.toFixed(2)}
              </span>
            </div>
          )}
        </div>

        {/* Execute Button */}
        <button
          onClick={onExecute}
          disabled={signal.risk_validation && !signal.risk_validation.valid}
          className={`w-full py-3 px-4 rounded-lg font-medium transition-all duration-200 flex items-center justify-center space-x-2 ${
            signal.risk_validation && !signal.risk_validation.valid
              ? 'bg-gray-700 text-gray-500 cursor-not-allowed'
              : getButtonColor() + ' hover:opacity-90'
          }`}
        >
          <Play className="w-4 h-4" />
          <span>
            {signal.risk_validation && !signal.risk_validation.valid 
              ? 'Trade Not Allowed' 
              : `Execute ${signal.action}`
            }
          </span>
        </button>

        {/* Disclaimer */}
        <div className="text-xs text-gray-500 text-center">
          Trading involves risk. Only trade with money you can afford to lose.
        </div>
      </div>
    </div>
  );
}
