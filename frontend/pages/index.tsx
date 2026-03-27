import { useState, useEffect } from 'react';
import Head from 'next/head';
import Dashboard from '../components/Dashboard';
import { BotStatus, Signal, Position, TradeHistory } from '../types/trading';

export default function Home() {
  const [botStatus, setBotStatus] = useState<BotStatus | null>(null);
  const [currentSignal, setCurrentSignal] = useState<Signal | null>(null);
  const [positions, setPositions] = useState<Position[]>([]);
  const [tradeHistory, setTradeHistory] = useState<TradeHistory[]>([]);
  const [selectedSymbol, setSelectedSymbol] = useState('EURUSD');
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Fetch bot status
  const fetchBotStatus = async () => {
    try {
      const response = await fetch('/api/status');
      if (response.ok) {
        const data = await response.json();
        setBotStatus(data);
      } else {
        setError('Failed to fetch bot status');
      }
    } catch (err) {
      setError('Error connecting to bot');
    }
  };

  // Fetch current signal
  const fetchSignal = async () => {
    try {
      const response = await fetch('/api/signal', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ symbol: selectedSymbol, use_ai_validation: true })
      });
      
      if (response.ok) {
        const data = await response.json();
        setCurrentSignal(data);
      }
    } catch (err) {
      console.error('Error fetching signal:', err);
    }
  };

  // Fetch positions
  const fetchPositions = async () => {
    try {
      const response = await fetch('/api/positions');
      if (response.ok) {
        const data = await response.json();
        setPositions(data.positions || []);
      }
    } catch (err) {
      console.error('Error fetching positions:', err);
    }
  };

  // Fetch trade history
  const fetchTradeHistory = async () => {
    try {
      const response = await fetch('/api/history?limit=50');
      if (response.ok) {
        const data = await response.json();
        setTradeHistory(data.history || []);
      }
    } catch (err) {
      console.error('Error fetching trade history:', err);
    }
  };

  // Initial data fetch
  useEffect(() => {
    const loadInitialData = async () => {
      setLoading(true);
      await Promise.all([
        fetchBotStatus(),
        fetchSignal(),
        fetchPositions(),
        fetchTradeHistory()
      ]);
      setLoading(false);
    };

    loadInitialData();
  }, [selectedSymbol]);

  // Set up polling for real-time updates
  useEffect(() => {
    if (!loading) {
      const interval = setInterval(() => {
        fetchBotStatus();
        fetchPositions();
      }, 5000); // Update every 5 seconds

      return () => clearInterval(interval);
    }
  }, [loading]);

  // Update signal every 30 seconds
  useEffect(() => {
    if (!loading) {
      const interval = setInterval(() => {
        fetchSignal();
      }, 30000); // Update signal every 30 seconds

      return () => clearInterval(interval);
    }
  }, [loading, selectedSymbol]);

  if (loading) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center">
        <div className="text-center">
          <div className="loading-spinner mx-auto mb-4"></div>
          <p className="text-gray-400">Loading Trading Dashboard...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="min-h-screen bg-slate-900 flex items-center justify-center">
        <div className="text-center">
          <div className="text-red-500 text-xl mb-4">⚠️ Error</div>
          <p className="text-gray-400">{error}</p>
          <button 
            onClick={() => window.location.reload()}
            className="mt-4 btn-primary"
          >
            Retry
          </button>
        </div>
      </div>
    );
  }

  return (
    <>
      <Head>
        <title>Forex Auto-Trading Bot Dashboard</title>
        <meta name="description" content="Professional forex trading dashboard" />
      </Head>
      
      <div className="min-h-screen bg-slate-900">
        <Dashboard
          botStatus={botStatus}
          currentSignal={currentSignal}
          positions={positions}
          tradeHistory={tradeHistory}
          selectedSymbol={selectedSymbol}
          onSymbolChange={setSelectedSymbol}
          onRefreshSignal={fetchSignal}
          onRefreshPositions={fetchPositions}
          onRefreshHistory={fetchTradeHistory}
        />
      </div>
    </>
  );
}
