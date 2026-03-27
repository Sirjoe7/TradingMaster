import { Activity, TrendingUp, Shield, Brain } from 'lucide-react';

export default function Header() {
  return (
    <header className="bg-slate-800 border-b border-slate-700">
      <div className="container mx-auto px-4 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            <div className="flex items-center space-x-2">
              <TrendingUp className="w-8 h-8 text-blue-500" />
              <h1 className="text-2xl font-bold text-white">Forex Auto-Trading Bot</h1>
            </div>
          </div>
          
          <div className="flex items-center space-x-6">
            <div className="flex items-center space-x-2 text-sm text-gray-400">
              <Activity className="w-4 h-4 text-green-500" />
              <span>Live Trading</span>
            </div>
            <div className="flex items-center space-x-2 text-sm text-gray-400">
              <Shield className="w-4 h-4 text-blue-500" />
              <span>AI Protected</span>
            </div>
            <div className="flex items-center space-x-2 text-sm text-gray-400">
              <Brain className="w-4 h-4 text-purple-500" />
              <span>Smart Analysis</span>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}
