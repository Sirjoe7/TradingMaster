import { TradeHistory } from '../types/trading';
import { Clock, TrendingUp, TrendingDown, Minus } from 'lucide-react';

interface HistoryPanelProps {
  history: TradeHistory[];
}

export default function HistoryPanel({ history }: HistoryPanelProps) {
  const getTradeIcon = (action: string) => {
    switch (action) {
      case 'BUY':
        return <TrendingUp className="w-4 h-4 text-green-400" />;
      case 'SELL':
        return <TrendingDown className="w-4 h-4 text-red-400" />;
      default:
        return <Minus className="w-4 h-4 text-gray-400" />;
    }
  };

  const totalProfit = history.reduce((sum, trade) => {
    return sum + (trade.execution?.profit || 0);
  }, 0);

  const winRate = history.length > 0 
    ? (history.filter(trade => trade.execution?.profit && trade.execution.profit > 0).length / history.length) * 100
    : 0;

  return (
    <div className="card">
      <div className="card-header">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Trade History</h3>
          <div className="flex items-center space-x-4 text-sm">
            <div>
              <span className="text-gray-400">Win Rate:</span>
              <span className={`ml-1 font-medium ${
                winRate >= 50 ? 'text-green-400' : 'text-red-400'
              }`}>
                {winRate.toFixed(1)}%
              </span>
            </div>
            <div>
              <span className="text-gray-400">Total:</span>
              <span className={`ml-1 font-medium ${
                totalProfit >= 0 ? 'text-green-400' : 'text-red-400'
              }`}>
                ${totalProfit.toFixed(2)}
              </span>
            </div>
          </div>
        </div>
      </div>

      {history.length === 0 ? (
        <div className="text-center py-8 text-gray-400">
          <Clock className="w-12 h-12 mx-auto mb-3 text-gray-600" />
          <p>No trade history</p>
        </div>
      ) : (
        <div className="space-y-2 max-h-96 overflow-y-auto">
          {history.map((trade, index) => (
            <div key={index} className="bg-slate-700 rounded-lg p-3">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  {getTradeIcon(trade.signal.action)}
                  <span className="font-medium text-sm">{trade.signal.symbol}</span>
                  <span className={`text-xs px-2 py-1 rounded ${
                    trade.signal.action === 'BUY' 
                      ? 'bg-green-900 text-green-300' 
                      : trade.signal.action === 'SELL'
                      ? 'bg-red-900 text-red-300'
                      : 'bg-gray-900 text-gray-300'
                  }`}>
                    {trade.signal.action}
                  </span>
                </div>
                <div className="text-right">
                  {trade.execution && (
                    <div className={`text-sm font-medium ${
                      trade.execution.profit >= 0 ? 'text-green-400' : 'text-red-400'
                    }`}>
                      ${trade.execution.profit.toFixed(2)}
                    </div>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-2 gap-4 text-xs text-gray-400">
                {trade.execution && (
                  <>
                    <div>
                      <span>Entry:</span>
                      <span className="ml-1 text-gray-300">
                        {trade.execution.price.toFixed(5)}
                      </span>
                    </div>
                    <div>
                      <span>Volume:</span>
                      <span className="ml-1 text-gray-300">
                        {trade.execution.volume}
                      </span>
                    </div>
                  </>
                )}
              </div>

              {trade.execution && (trade.execution.sl || trade.execution.tp) && (
                <div className="grid grid-cols-2 gap-4 text-xs text-gray-400 mt-2">
                  {trade.execution.sl && (
                    <div>
                      <span>SL:</span>
                      <span className="ml-1 text-red-400">
                        {trade.execution.sl.toFixed(5)}
                      </span>
                    </div>
                  )}
                  {trade.execution.tp && (
                    <div>
                      <span>TP:</span>
                      <span className="ml-1 text-green-400">
                        {trade.execution.tp.toFixed(5)}
                      </span>
                    </div>
                  )}
                </div>
              )}

              <div className="flex items-center justify-between mt-2 pt-2 border-t border-slate-600">
                <div className="text-xs text-gray-500">
                  {new Date(trade.timestamp).toLocaleString()}
                </div>
                <div className="flex items-center space-x-2">
                  {trade.execution?.profit && (
                    <span className={`text-xs px-2 py-1 rounded ${
                      trade.execution.profit > 0 
                        ? 'bg-green-900 text-green-300' 
                        : trade.execution.profit < 0
                        ? 'bg-red-900 text-red-300'
                        : 'bg-gray-900 text-gray-300'
                    }`}>
                      {trade.execution.profit > 0 ? 'PROFIT' : 
                       trade.execution.profit < 0 ? 'LOSS' : 'BREAKEVEN'}
                    </span>
                  )}
                  <span className={`text-xs px-2 py-1 rounded ${
                    trade.status === 'EXECUTED' 
                      ? 'bg-blue-900 text-blue-300'
                      : 'bg-gray-900 text-gray-300'
                  }`}>
                    {trade.status}
                  </span>
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
