import { Power, XCircle } from 'lucide-react';

interface ControlPanelProps {
  autoTradingEnabled: boolean;
  onToggleAutoTrading: () => void;
  onCloseAllPositions: () => void;
}

export default function ControlPanel({
  autoTradingEnabled,
  onToggleAutoTrading,
  onCloseAllPositions
}: ControlPanelProps) {
  return (
    <div className="card">
      <div className="card-header">
        <h3 className="text-lg font-semibold">Control Panel</h3>
      </div>

      <div className="space-y-4">
        {/* Auto Trading Toggle */}
        <div>
          <label className="flex items-center justify-between cursor-pointer">
            <span className="text-sm font-medium text-gray-300">Auto Trading</span>
            <div className="relative">
              <input
                type="checkbox"
                checked={autoTradingEnabled}
                onChange={onToggleAutoTrading}
                className="sr-only"
              />
              <div className={`block w-14 h-8 rounded-full transition-colors ${
                autoTradingEnabled ? 'bg-green-600' : 'bg-gray-600'
              }`}></div>
              <div className={`absolute left-1 top-1 bg-white w-6 h-6 rounded-full transition-transform ${
                autoTradingEnabled ? 'translate-x-6' : 'translate-x-0'
              }`}></div>
            </div>
          </label>
          <p className="text-xs text-gray-500 mt-1">
            {autoTradingEnabled ? 'Bot will execute trades automatically' : 'Manual trading only'}
          </p>
        </div>

        {/* Quick Actions */}
        <div className="space-y-2">
          <h4 className="text-sm font-medium text-gray-300">Quick Actions</h4>
          
          <button
            onClick={onCloseAllPositions}
            className="w-full btn-danger flex items-center justify-center space-x-2"
          >
            <XCircle className="w-4 h-4" />
            <span>Close All Positions</span>
          </button>
        </div>

        {/* Bot Status */}
        <div className="border-t border-slate-700 pt-4">
          <h4 className="text-sm font-medium text-gray-300 mb-3">Bot Status</h4>
          
          <div className="space-y-2">
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-400">Auto Trading</span>
              <span className={`badge ${
                autoTradingEnabled ? 'badge-success' : 'badge-warning'
              }`}>
                {autoTradingEnabled ? 'Enabled' : 'Disabled'}
              </span>
            </div>
            
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-400">AI Validation</span>
              <span className="badge badge-info">Active</span>
            </div>
            
            <div className="flex items-center justify-between text-sm">
              <span className="text-gray-400">Risk Management</span>
              <span className="badge badge-success">Active</span>
            </div>
          </div>
        </div>

        {/* Risk Settings Display */}
        <div className="border-t border-slate-700 pt-4">
          <h4 className="text-sm font-medium text-gray-300 mb-3">Risk Settings</h4>
          
          <div className="space-y-2 text-sm">
            <div className="flex justify-between">
              <span className="text-gray-400">Risk per Trade</span>
              <span className="font-medium">2%</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Max Spread</span>
              <span className="font-medium">20 pts</span>
            </div>
            <div className="flex justify-between">
              <span className="text-gray-400">Min R/R Ratio</span>
              <span className="font-medium">1:1</span>
            </div>
          </div>
        </div>

        {/* Emergency Stop */}
        <div className="border-t border-slate-700 pt-4">
          <button
            onClick={onToggleAutoTrading}
            className={`w-full py-2 px-4 rounded-lg font-medium transition-colors flex items-center justify-center space-x-2 ${
              autoTradingEnabled 
                ? 'bg-red-600 hover:bg-red-700 text-white' 
                : 'bg-gray-600 hover:bg-gray-700 text-white'
            }`}
          >
            <Power className="w-4 h-4" />
            <span>{autoTradingEnabled ? 'Emergency Stop' : 'Start Trading'}</span>
          </button>
        </div>
      </div>
    </div>
  );
}
