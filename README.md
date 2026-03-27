# Forex Auto-Trading Bot 🚀

A comprehensive, production-ready forex auto-trading system with AI-powered validation, built with Python FastAPI backend and Next.js frontend.

## 🎯 Features

### Core Trading Engine
- **MT5 Integration**: Full MetaTrader 5 integration for live trading
- **Technical Analysis**: Advanced indicators (RSI, EMA, MACD, ATR, Bollinger Bands, Stochastic, ADX)
- **Multi-Timeframe Analysis**: M15, H1, H4 timeframe confirmation
- **Smart Signal Generation**: Trend detection with pullback entries
- **Risk Management**: Position sizing, stop loss/take profit, risk/reward validation

### AI Validation
- **Claude AI Integration**: Trade validation using Anthropic's Claude API
- **Confidence Scoring**: AI assigns confidence levels to trades
- **Risk Assessment**: AI identifies potential risk factors and strengths
- **Structured Reasoning**: Clear explanations for trade decisions

### Modern Dashboard
- **Real-time Updates**: Live price feeds and position monitoring
- **Professional UI**: Dark theme, responsive design with TailwindCSS
- **Interactive Charts**: TradingView-style chart interface
- **Trade Management**: Manual trade execution and position management
- **Performance Analytics**: Win rate, profit/loss tracking, trade history

### Safety Features
- **Auto Trading Toggle**: Enable/disable automatic trading
- **Risk Controls**: Maximum risk per trade, spread validation
- **Emergency Stop**: One-click position closure
- **Comprehensive Logging**: Full trade history and performance tracking

## 🏗️ Architecture

```
├── backend/                 # FastAPI Python Backend
│   ├── main.py             # Main API server
│   ├── mt5_connector.py    # MT5 integration
│   ├── trader.py           # Trading engine
│   ├── strategy.py         # Technical analysis
│   ├── ai_module.py        # AI validation
│   └── risk_manager.py    # Risk management
├── frontend/               # Next.js Frontend
│   ├── components/         # React components
│   ├── pages/             # Next.js pages
│   ├── types/             # TypeScript types
│   └── styles/            # CSS styles
└── README.md
```

## 🚀 Quick Start

### Prerequisites

1. **Python 3.8+**
2. **Node.js 16+**
3. **MetaTrader 5** installed and running
4. **Claude API key** (optional, for AI validation)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd TradingMaster
```

2. **Backend Setup**
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
cd backend
pip install -r requirements.txt
```

3. **Environment Configuration**
```bash
# Copy environment template
cp ../.env.example .env

# Edit with your credentials
nano .env
```

Add your configuration:
```env
# MetaTrader 5 Configuration
MT5_LOGIN=your_mt5_login
MT5_PASSWORD=your_mt5_password
MT5_SERVER=your_mt5_server

# Claude AI API (optional)
CLAUDE_API_KEY=your_claude_api_key

# Trading Configuration
RISK_PER_TRADE=0.02
DEFAULT_LOT_SIZE=0.01
MAX_SPREAD_POINTS=20
```

4. **Frontend Setup**
```bash
cd ../frontend
npm install
```

### Running the Application

1. **Start the Backend**
```bash
cd backend
python main.py
```
The API will be available at `http://localhost:8000`

2. **Start the Frontend**
```bash
cd frontend
npm run dev
```
The dashboard will be available at `http://localhost:3000`

3. **Access the Application**
- Open your browser and navigate to `http://localhost:3000`
- The dashboard will connect to the backend automatically

## 📊 API Endpoints

### Trading Operations
- `POST /api/signal` - Generate trading signal
- `POST /api/trade` - Execute manual trade
- `GET /api/positions` - Get open positions
- `POST /api/close-position` - Close specific position
- `POST /api/close-all-positions` - Close all positions

### Bot Control
- `GET /api/status` - Get bot status
- `POST /api/toggle-auto-trading` - Toggle auto trading
- `GET /api/history` - Get trade history

### Market Data
- `GET /api/symbols` - Get available symbols
- `GET /api/market-insights/{symbol}` - Get AI market insights

### System
- `GET /api/health` - Health check

## 🎛️ Dashboard Features

### Main Dashboard
- **Live Status**: Bot connection, auto-trading status, account balance
- **Signal Display**: Current trading signal with confidence score
- **Interactive Chart**: Price chart with technical indicators
- **Trade Panel**: Manual trade execution with risk validation
- **Control Panel**: Auto-trading toggle and emergency controls

### Position Management
- **Open Positions**: Real-time position monitoring
- **Quick Actions**: Close individual or all positions
- **P&L Tracking**: Live profit/loss updates

### Trade History
- **Complete History**: All executed trades
- **Performance Metrics**: Win rate, total profit/loss
- **Detailed Information**: Entry, exit, profit, timestamps

### AI Insights
- **Validation Results**: AI approval/rejection with reasoning
- **Confidence Scores**: AI confidence levels
- **Risk Factors**: Identified risks and strengths
- **Recommendations**: AI trading recommendations

## 🔧 Configuration

### Risk Management
- **Risk per Trade**: Percentage of account to risk (default: 2%)
- **Maximum Spread**: Maximum allowed spread in points (default: 20)
- **Default Lot Size**: Default position size (default: 0.01)

### Trading Strategy
- **Timeframes**: M15, H1, H4 analysis
- **Indicators**: RSI(14), EMA(50,200), MACD, ATR(14)
- **Entry Logic**: Trend + pullback confirmation
- **Exit Logic**: ATR-based stop loss and take profit

### AI Validation
- **Provider**: Anthropic Claude API
- **Model**: Claude-3-Sonnet
- **Validation Criteria**: Technical setup, risk/reward, market conditions

## 🛡️ Safety Considerations

### Trading Risks
- **Market Risk**: Forex trading involves substantial risk
- **Technical Risk**: API failures, connection issues
- **AI Limitations**: AI validation is not foolproof

### Recommended Practices
1. **Start Small**: Use minimum position sizes initially
2. **Monitor Closely**: Watch the bot's behavior carefully
3. **Set Limits**: Use appropriate risk management settings
4. **Test Thoroughly**: Use demo accounts before live trading
5. **Keep Logs**: Monitor trade history and performance

### Emergency Procedures
- **Emergency Stop**: Use the "Emergency Stop" button to halt all trading
- **Manual Override**: Disable auto-trading at any time
- **Close All**: Use "Close All Positions" to exit all trades immediately

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## ⚠️ Disclaimer

**IMPORTANT**: This software is for educational and demonstration purposes. Forex trading involves substantial risk of loss and is not suitable for all investors. Never trade with money you cannot afford to lose. The authors are not responsible for any financial losses incurred while using this software.

Always:
- Start with a demo account
- Use proper risk management
- Understand the risks involved
- Consult with financial professionals if needed

## 🆘 Support

If you encounter issues:
1. Check the logs for error messages
2. Verify your MT5 connection and credentials
3. Ensure your API keys are correctly configured
4. Check the documentation for troubleshooting steps

For additional support, please open an issue on the GitHub repository.

---

**Happy Trading! 🚀📈**
