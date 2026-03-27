import { useState } from 'react';
import { BotStatus, Signal, Position, TradeHistory } from '../types/trading';
import Header from './Header';
import StatusCard from './StatusCard';
import SignalCard from './SignalCard';
import ChartSection from './ChartSection';
import TradePanel from './TradePanel';
import ControlPanel from './ControlPanel';
import PositionsPanel from './PositionsPanel';
import HistoryPanel from './HistoryPanel';
import AIInsightsPanel from './AIInsightsPanel';

interface DashboardProps {
  botStatus: BotStatus | null;
  currentSignal: Signal | null;
  positions: Position[];
  tradeHistory: TradeHistory[];
  selectedSymbol: string;
  onSymbolChange: (symbol: string) => void;
  onRefreshSignal: () => void;
  onRefreshPositions: () => void;
  onRefreshHistory: () => void;
}

export default function Dashboard({
  botStatus,
  currentSignal,
  positions,
  tradeHistory,
  selectedSymbol,
  onSymbolChange,
  onRefreshSignal,
  onRefreshPositions,
  onRefreshHistory
}: DashboardProps) {
  const [autoTradingEnabled, setAutoTradingEnabled] = useState(false);

  // Toggle auto trading
  const toggleAutoTrading = async () => {
    try {
      const response = await fetch('/api/toggle-auto-trading', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ enabled: !autoTradingEnabled })
      });

      if (response.ok) {
        const data = await response.json();
        setAutoTradingEnabled(data.auto_trading_enabled);
        onRefreshSignal(); // Refresh status
      }
    } catch (error) {
      console.error('Error toggling auto trading:', error);
    }
  };

  // Update auto trading state when bot status changes
  useState(() => {
    if (botStatus) {
      setAutoTradingEnabled(botStatus.auto_trading_enabled);
    }
  });

  return (
    <div className="min-h-screen bg-slate-900 text-white">
      <Header />
      
      <div className="container mx-auto px-4 py-6">
        {/* Status Row */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
          <StatusCard
            title="Bot Status"
            value={botStatus?.mt5_connected ? 'Connected' : 'Disconnected'}
            status={botStatus?.mt5_connected ? 'online' : 'offline'}
          />
          <StatusCard
            title="Auto Trading"
            value={autoTradingEnabled ? 'Enabled' : 'Disabled'}
            status={autoTradingEnabled ? 'success' : 'warning'}
          />
          <StatusCard
            title="Open Positions"
            value={positions.length.toString()}
            status="info"
          />
          <StatusCard
            title="Account Balance"
            value={`$${botStatus?.account_balance?.toFixed(2) || '0.00'}`}
            status="neutral"
          />
        </div>

        {/* Main Content Grid */}
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Left Column - Chart and Signal */}
          <div className="lg:col-span-2 space-y-6">
            {/* Chart Section */}
            <ChartSection
              symbol={selectedSymbol}
              onSymbolChange={onSymbolChange}
            />

            {/* Signal Card */}
            <SignalCard
              signal={currentSignal}
              onRefresh={onRefreshSignal}
            />

            {/* Trade Panel */}
            {currentSignal && currentSignal.action !== 'HOLD' && (
              <TradePanel
                signal={currentSignal}
                onExecute={async () => {
                  try {
                    const response = await fetch('/api/trade', {
                      method: 'POST',
                      headers: { 'Content-Type': 'application/json' },
                      body: JSON.stringify({
                        symbol: currentSignal.symbol,
                        action: currentSignal.action,
                        entry_price: currentSignal.entry_price,
                        stop_loss: currentSignal.stop_loss,
                        take_profit: currentSignal.take_profit
                      })
                    });

                    if (response.ok) {
                      onRefreshPositions();
                      onRefreshHistory();
                    }
                  } catch (error) {
                    console.error('Error executing trade:', error);
                  }
                }}
              />
            )}
          </div>

          {/* Right Column - Controls and Info */}
          <div className="space-y-6">
            {/* Control Panel */}
            <ControlPanel
              autoTradingEnabled={autoTradingEnabled}
              onToggleAutoTrading={toggleAutoTrading}
              onCloseAllPositions={async () => {
                try {
                  const response = await fetch('/api/close-all-positions', {
                    method: 'POST'
                  });
                  if (response.ok) {
                    onRefreshPositions();
                  }
                } catch (error) {
                  console.error('Error closing positions:', error);
                }
              }}
            />

            {/* AI Insights */}
            {currentSignal?.ai_validation && (
              <AIInsightsPanel
                aiValidation={currentSignal.ai_validation}
              />
            )}

            {/* Quick Stats */}
            <div className="card">
              <h3 className="text-lg font-semibold mb-4">Quick Stats</h3>
              <div className="space-y-2">
                <div className="flex justify-between">
                  <span className="text-gray-400">Total Trades:</span>
                  <span>{botStatus?.total_trades || 0}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Win Rate:</span>
                  <span>
                    {tradeHistory.length > 0 
                      ? `${((tradeHistory.filter(t => t.execution?.profit && t.execution.profit > 0).length / tradeHistory.length) * 100).toFixed(1)}%`
                      : 'N/A'
                    }
                  </span>
                </div>
                <div className="flex justify-between">
                  <span className="text-gray-400">Current P&L:</span>
                  <span className={positions.reduce((sum, pos) => sum + pos.profit, 0) >= 0 ? 'text-green-400' : 'text-red-400'}>
                    ${positions.reduce((sum, pos) => sum + pos.profit, 0).toFixed(2)}
                  </span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Bottom Sections */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6 mt-6">
          {/* Open Positions */}
          <PositionsPanel
            positions={positions}
            onClosePosition={async (ticket: number) => {
              try {
                const response = await fetch('/api/close-position', {
                  method: 'POST',
                  headers: { 'Content-Type': 'application/json' },
                  body: JSON.stringify({ ticket })
                });
                if (response.ok) {
                  onRefreshPositions();
                  onRefreshHistory();
                }
              } catch (error) {
                console.error('Error closing position:', error);
              }
            }}
          />

          {/* Trade History */}
          <HistoryPanel
            history={tradeHistory}
          />
        </div>
      </div>
    </div>
  );
}
