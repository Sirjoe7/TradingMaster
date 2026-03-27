import { Position } from '../types/trading';
import { XCircle, TrendingUp, TrendingDown } from 'lucide-react';

interface PositionsPanelProps {
  positions: Position[];
  onClosePosition: (ticket: number) => void;
}

export default function PositionsPanel({ positions, onClosePosition }: PositionsPanelProps) {
  const totalPnL = positions.reduce((sum, pos) => sum + pos.profit, 0);

  return (
    <div className="card">
      <div className="card-header">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Open Positions</h3>
          <div className={`text-sm font-medium ${
            totalPnL >= 0 ? 'text-green-400' : 'text-red-400'
          }`}>
            P&L: ${totalPnL.toFixed(2)}
          </div>
        </div>
      </div>

      {positions.length === 0 ? (
        <div className="text-center py-8 text-gray-400">
          <TrendingUp className="w-12 h-12 mx-auto mb-3 text-gray-600" />
          <p>No open positions</p>
        </div>
      ) : (
        <div className="space-y-3">
          {positions.map((position) => (
            <div key={position.ticket} className="bg-slate-700 rounded-lg p-4">
              <div className="flex items-center justify-between mb-2">
                <div className="flex items-center space-x-2">
                  {position.type === 'BUY' ? (
                    <TrendingUp className="w-4 h-4 text-green-400" />
                  ) : (
                    <TrendingDown className="w-4 h-4 text-red-400" />
                  )}
                  <span className="font-medium">{position.symbol}</span>
                  <span className={`text-sm px-2 py-1 rounded ${
                    position.type === 'BUY' 
                      ? 'bg-green-900 text-green-300' 
                      : 'bg-red-900 text-red-300'
                  }`}>
                    {position.type}
                  </span>
                </div>
                <button
                  onClick={() => onClosePosition(position.ticket)}
                  className="p-1 hover:bg-slate-600 rounded transition-colors"
                  title="Close position"
                >
                  <XCircle className="w-4 h-4 text-red-400" />
                </button>
              </div>

              <div className="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <p className="text-gray-400">Volume</p>
                  <p className="font-medium">{position.volume}</p>
                </div>
                <div>
                  <p className="text-gray-400">Open Price</p>
                  <p className="font-medium">{position.price_open.toFixed(5)}</p>
                </div>
                <div>
                  <p className="text-gray-400">Current Price</p>
                  <p className="font-medium">{position.price_current.toFixed(5)}</p>
                </div>
                <div>
                  <p className="text-gray-400">Profit</p>
                  <p className={`font-medium ${
                    position.profit >= 0 ? 'text-green-400' : 'text-red-400'
                  }`}>
                    ${position.profit.toFixed(2)}
                  </p>
                </div>
              </div>

              {(position.sl || position.tp) && (
                <div className="grid grid-cols-2 gap-4 text-sm mt-3 pt-3 border-t border-slate-600">
                  {position.sl && (
                    <div>
                      <p className="text-gray-400">Stop Loss</p>
                      <p className="font-medium text-red-400">
                        {position.sl.toFixed(5)}
                      </p>
                    </div>
                  )}
                  {position.tp && (
                    <div>
                      <p className="text-gray-400">Take Profit</p>
                      <p className="font-medium text-green-400">
                        {position.tp.toFixed(5)}
                      </p>
                    </div>
                  )}
                </div>
              )}

              <div className="text-xs text-gray-500 mt-2">
                Opened: {new Date(position.time).toLocaleString()}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
