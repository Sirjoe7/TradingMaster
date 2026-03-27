import { useEffect, useRef } from 'react';

interface ChartSectionProps {
  symbol: string;
  onSymbolChange: (symbol: string) => void;
}

export default function ChartSection({ symbol, onSymbolChange }: ChartSectionProps) {
  const chartContainerRef = useRef<HTMLDivElement>(null);

  const forexPairs = [
    'EURUSD', 'GBPUSD', 'USDJPY', 'USDCHF', 'AUDUSD', 'USDCAD',
    'NZDUSD', 'EURGBP', 'EURJPY', 'GBPJPY', 'EURCHF', 'GBPCHF'
  ];

  useEffect(() => {
    // This is a placeholder for chart implementation
    // In a real implementation, you would use TradingView Lightweight Charts
    // or a similar charting library to display candlestick data
    console.log(`Chart for ${symbol} would be rendered here`);
  }, [symbol]);

  return (
    <div className="card">
      <div className="card-header">
        <div className="flex items-center justify-between">
          <h3 className="text-lg font-semibold">Chart - {symbol}</h3>
          <select
            value={symbol}
            onChange={(e) => onSymbolChange(e.target.value)}
            className="select-field text-sm"
          >
            {forexPairs.map(pair => (
              <option key={pair} value={pair}>{pair}</option>
            ))}
          </select>
        </div>
      </div>
      
      <div className="chart-container bg-slate-900 rounded-lg flex items-center justify-center">
        <div className="text-center text-gray-400">
          <div className="mb-4">
            <svg className="w-16 h-16 mx-auto text-gray-600" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
          </div>
          <p className="text-sm">Interactive Chart</p>
          <p className="text-xs mt-2">Candlestick chart with technical indicators</p>
          <p className="text-xs text-gray-500 mt-1">
            Chart implementation would use TradingView Lightweight Charts
          </p>
        </div>
      </div>

      <div className="mt-4 grid grid-cols-4 gap-4 text-xs">
        <div className="text-center">
          <p className="text-gray-400">1M</p>
          <p className="font-medium">Timeframe</p>
        </div>
        <div className="text-center">
          <p className="text-gray-400">RSI(14)</p>
          <p className="font-medium">52.3</p>
        </div>
        <div className="text-center">
          <p className="text-gray-400">MACD</p>
          <p className="font-medium">0.0012</p>
        </div>
        <div className="text-center">
          <p className="text-gray-400">ATR(14)</p>
          <p className="font-medium">0.0045</p>
        </div>
      </div>
    </div>
  );
}
