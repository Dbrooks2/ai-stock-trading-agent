# 🤖 AI Stock Trading Agent

A sophisticated reinforcement learning-based stock trading system using PPO (Proximal Policy Optimization) with live trading capabilities, comprehensive technical analysis, and advanced risk management.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Trading](https://img.shields.io/badge/trading-live%20%26%20paper-orange.svg)
![AI](https://img.shields.io/badge/AI-PPO%20RL-red.svg)

## 🚀 Features

### 🧠 **Advanced AI Trading**
- **PPO Reinforcement Learning** model trained on 5 years of market data
- **50+ Technical Indicators** (RSI, MACD, Bollinger Bands, Stochastic, etc.)
- **Multi-stock Analysis** (25+ stocks across different sectors)
- **Real-time Predictions** with confidence levels
- **Risk-adjusted Decision Making** prioritizing capital preservation

### 📊 **Comprehensive Analysis**
- **Technical Analysis Dashboard** with 8 different chart types
- **Sector Analysis** across Big Tech, Semiconductors, Fintech, etc.
- **Correlation Analysis** between stocks and indicators
- **Performance Leaderboards** with risk metrics
- **Live Prediction Heatmaps** with action recommendations

### 💰 **Live Trading Integration**
- **Paper Trading Mode** (safe by default)
- **Multiple Broker Support** (Alpaca, Interactive Brokers, TD Ameritrade)
- **Advanced Risk Management** with position limits and stop-losses
- **Manual Approval System** for all trades
- **Comprehensive Logging** and performance tracking

### 🛡️ **Safety Features**
- **Daily Loss Limits** (default 2%)
- **Position Size Limits** (default 10% per stock)
- **Trade Frequency Controls** (5-minute cooldowns)
- **Emergency Stop Mechanisms**
- **Extensive Documentation** and safety guides

## 📈 Model Performance

Based on the [Hugging Face model](https://huggingface.co/Adilbai/stock-trading-rl-agent):

| Stock     | Total Return  | Sharpe Ratio | Max Drawdown | Win Rate   |
|-----------|---------------|--------------|--------------|------------|
| **MSFT**  | **7,243.44%** | 0.56         | 164.60%      | **52.11%** |
| **AMZN**  | **162.87%**   | **0.74**     | 187.11%      | 6.72%      |
| **TSLA**  | 109.91%       | -0.22        | **145.29%**  | 44.76%     |

## 🛠️ Installation

### Prerequisites
- Python 3.8+
- pip package manager
- Internet connection for data feeds

### Quick Setup
```bash
# Clone the repository
git clone https://github.com/yourusername/ai-trading-agent.git
cd ai-trading-agent

# Install dependencies
pip install -r requirements.txt

# Download the AI model (automatic on first run)
python download_model.py

# Test the system
python run_trading_agent.py
```

## 🎯 Quick Start

### 1. **Get AI Predictions**
```bash
python run_trading_agent.py
# Choose option 2: Get Live Predictions
```

### 2. **Run Backtesting**
```bash
python run_trading_agent.py
# Choose option 1: Run Backtest
```

### 3. **Create Visualizations**
```bash
python create_visualizations.py
# Choose option 6: Create All Visualizations
```

### 4. **Paper Trading (SAFE)**
```bash
python live_trading_integration.py
# Choose Paper Trading mode
# Test with virtual money first!
```

## 📊 Available Visualizations

The system generates multiple comprehensive visualizations:

- **📈 Technical Analysis Dashboards** - Complete technical analysis with 8 chart types
- **🔥 Prediction Heatmaps** - Current AI recommendations with confidence levels  
- **🔗 Correlation Analysis** - Market correlation matrices
- **🏆 Performance Leaderboards** - Risk-adjusted performance rankings
- **🏢 Sector Analysis** - Analysis across different market sectors

## 🏦 Broker Integration

### Supported Brokers

#### Alpaca Markets (Recommended)
- ✅ Free paper trading
- ✅ Easy API integration
- ✅ No minimum deposit
- ✅ US markets

#### Interactive Brokers
- ✅ Global markets
- ✅ Professional platform
- ✅ Advanced order types
- ⚠️ Requires TWS/Gateway

#### TD Ameritrade / Schwab
- ⚠️ Limited new API access
- ✅ Existing users supported

### Setup Instructions
```bash
# Setup broker credentials
python broker_integrations.py
# Follow the interactive setup process
```

## 🤖 AI Model Details

### Architecture
- **Algorithm**: Proximal Policy Optimization (PPO)
- **Observation Space**: 3,008 features (50 indicators × 60 lookback + 8 portfolio features)
- **Action Space**: Hybrid (Action Type + Position Size)
- **Training Data**: 5 years of FAANG stock data
- **Training Steps**: 500,000 timesteps

### Technical Indicators (50 total)
- **Trend**: SMA (5,10,20,50,100,200), EMA (5,10,12,26,50)
- **Momentum**: RSI, MACD, Stochastic, Williams %R
- **Volatility**: Bollinger Bands, ATR, volatility measures
- **Volume**: OBV, volume ratios, volume moving averages
- **Oscillators**: CCI, MFI, custom indicators

## 📁 Project Structure

```
ai-trading-agent/
├── 🤖 AI & Trading Core
│   ├── run_trading_agent.py      # Main trading application
│   ├── data_processor.py         # Technical analysis & data processing
│   ├── trading_environment.py    # RL trading environment
│   └── download_model.py         # Model download utility
│
├── 💰 Live Trading
│   ├── live_trading_integration.py  # Live trading manager
│   ├── broker_integrations.py       # Multi-broker support
│   └── LIVE_TRADING_SAFETY.md       # Safety documentation
│
├── 📊 Visualizations
│   ├── create_visualizations.py     # Standard visualizations
│   └── enhanced_visualizations.py   # Advanced sector analysis
│
├── 🏗️ Models & Config
│   ├── models/                      # AI model files
│   │   ├── final_model.zip         # Trained PPO model
│   │   ├── scaler.pkl             # Data preprocessing
│   │   └── config.json            # Model configuration
│   └── requirements.txt           # Python dependencies
│
└── 📚 Documentation
    ├── README.md                  # This file
    ├── LIVE_TRADING_SAFETY.md     # Safety guide
    └── .gitignore                 # Git ignore rules
```

## ⚠️ Important Safety Information

### 🚨 Risk Warning
- **This system involves real money trading**
- **You can lose money, including your entire investment**
- **Past performance does not guarantee future results**
- **Always start with paper trading**
- **Never trade with money you cannot afford to lose**

### 🛡️ Safety Checklist
- [ ] Read `LIVE_TRADING_SAFETY.md` completely
- [ ] Test thoroughly in paper trading mode
- [ ] Start with small amounts ($100-500)
- [ ] Use all safety limits
- [ ] Monitor performance daily
- [ ] Have an exit strategy

## 🎯 Usage Examples

### Basic Prediction
```python
from run_trading_agent import StockTradingAgent

agent = StockTradingAgent()
agent.load_model()
agent.setup_environment()

# Get prediction for a stock
prediction = agent.run_live_prediction("AAPL")
print(f"Action: {prediction['action_type']}")
print(f"Confidence: {prediction['position_size']:.1%}")
```

### Paper Trading
```python
from live_trading_integration import LiveTradingManager

manager = LiveTradingManager(
    paper_trading=True,
    max_position_size=0.10,
    daily_loss_limit=0.02
)

# Process trading signals
manager.process_trading_signals(["AAPL", "MSFT", "TSLA"])
```

### Custom Visualization
```python
from create_visualizations import TradingVisualizer

visualizer = TradingVisualizer()
visualizer.create_technical_analysis_dashboard("AAPL")
```

## 🔧 Configuration

### Model Configuration (`models/config.json`)
```json
{
  "data": {
    "tickers": ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", ...],
    "period": "5y",
    "interval": "1d"
  },
  "environment": {
    "initial_balance": 10000,
    "transaction_cost": 0.001,
    "max_position_size": 1.0,
    "lookback_window": 60
  }
}
```

### Trading Configuration
```python
# Conservative settings (recommended)
LiveTradingManager(
    paper_trading=True,
    max_position_size=0.05,      # 5% max per stock
    daily_loss_limit=0.01,       # 1% daily loss limit
    require_manual_approval=True
)
```

## 📊 Performance Monitoring

The system tracks comprehensive metrics:
- Total return vs benchmark
- Sharpe ratio (risk-adjusted return)
- Maximum drawdown
- Win rate percentage
- Trade frequency and costs
- Sector allocation

## 🤝 Contributing

Contributions are welcome! Please feel free to:

1. **Report Issues** - Found a bug? Let us know!
2. **Suggest Features** - Have ideas for improvements?
3. **Submit Pull Requests** - Code contributions welcome
4. **Improve Documentation** - Help make it clearer
5. **Share Results** - Show your trading performance

### Development Setup
```bash
# Fork the repository
git clone https://github.com/yourusername/ai-trading-agent.git
cd ai-trading-agent

# Create development environment
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt

# Run tests
python -m pytest tests/
```

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚖️ Disclaimer

This software is for educational and research purposes only. It does not constitute financial advice, and the authors are not responsible for any financial losses incurred through its use. Always consult with qualified financial professionals before making investment decisions.

## 🔗 Links & Resources

- **Hugging Face Model**: [Adilbai/stock-trading-rl-agent](https://huggingface.co/Adilbai/stock-trading-rl-agent)
- **Stable-Baselines3**: [Documentation](https://stable-baselines3.readthedocs.io/)
- **Alpaca Markets**: [API Documentation](https://alpaca.markets/docs/)
- **PPO Paper**: [Proximal Policy Optimization](https://arxiv.org/abs/1707.06347)

## 📞 Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/ai-trading-agent/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/ai-trading-agent/discussions)
- **Documentation**: See `LIVE_TRADING_SAFETY.md` for detailed guides

---

**🚀 Ready to revolutionize your trading with AI?**

Start with paper trading and work your way up! Remember: this is a tool to assist your trading decisions, not a guarantee of profits. Trade responsibly! 📈

---

*Made with ❤️ by AI Trading Enthusiasts*
*Last updated: September 2025*#   a i - s t o c k - t r a d i n g - a g e n t  
 