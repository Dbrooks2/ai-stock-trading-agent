#!/usr/bin/env python3
"""
Live Trading Integration for AI Stock Trading Agent
⚠️ WARNING: This involves real money trading. Use with extreme caution!
"""

import pandas as pd
import numpy as np
import time
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional
import warnings
warnings.filterwarnings('ignore')

from run_trading_agent import StockTradingAgent

class LiveTradingManager:
    """
    Live trading manager with multiple broker integrations and safety features
    
    ⚠️ IMPORTANT SAFETY FEATURES:
    - Paper trading mode by default
    - Position limits and risk controls
    - Daily loss limits
    - Manual approval for trades
    - Comprehensive logging
    """
    
    def __init__(self, 
                 paper_trading: bool = True,
                 max_position_size: float = 0.1,  # Max 10% of portfolio per stock
                 daily_loss_limit: float = 0.02,  # Max 2% daily loss
                 require_manual_approval: bool = True):
        
        self.paper_trading = paper_trading
        self.max_position_size = max_position_size
        self.daily_loss_limit = daily_loss_limit
        self.require_manual_approval = require_manual_approval
        
        # Initialize AI agent
        self.agent = StockTradingAgent()
        self.agent.load_model()
        self.agent.setup_environment()
        
        # Trading state
        self.positions = {}
        self.cash_balance = 100000.0  # Starting with $100k for paper trading
        self.daily_pnl = 0.0
        self.trade_log = []
        self.last_trade_time = {}
        
        # Safety limits
        self.min_trade_interval = 300  # 5 minutes between trades for same stock
        self.max_trades_per_day = 20
        self.trades_today = 0
        
        print(f"🤖 Live Trading Manager Initialized")
        print(f"   Mode: {'📄 PAPER TRADING' if paper_trading else '💰 LIVE TRADING'}")
        print(f"   Max position size: {max_position_size:.1%}")
        print(f"   Daily loss limit: {daily_loss_limit:.1%}")
        print(f"   Manual approval: {'✅' if require_manual_approval else '❌'}")
        
    def get_real_time_price(self, ticker: str) -> Optional[float]:
        """
        Get real-time price for a ticker
        In production, this would connect to your broker's API
        For now, we'll simulate with recent data
        """
        try:
            import yfinance as yf
            stock = yf.Ticker(ticker)
            
            # Get the most recent price
            hist = stock.history(period="1d", interval="1m")
            if not hist.empty:
                current_price = hist['Close'].iloc[-1]
                return float(current_price)
            else:
                print(f"❌ No real-time data for {ticker}")
                return None
                
        except Exception as e:
            print(f"❌ Error getting price for {ticker}: {e}")
            return None
    
    def check_safety_limits(self, ticker: str, action: str, quantity: int, price: float) -> bool:
        """Check if trade passes all safety limits"""
        
        # Check daily trade limit
        if self.trades_today >= self.max_trades_per_day:
            print(f"⚠️ Daily trade limit reached ({self.max_trades_per_day})")
            return False
        
        # Check minimum time between trades
        if ticker in self.last_trade_time:
            time_since_last = time.time() - self.last_trade_time[ticker]
            if time_since_last < self.min_trade_interval:
                print(f"⚠️ Too soon to trade {ticker} again. Wait {self.min_trade_interval - time_since_last:.0f}s")
                return False
        
        # Check position size limit
        trade_value = quantity * price
        portfolio_value = self.cash_balance + sum(pos['value'] for pos in self.positions.values())
        
        if action == "BUY":
            position_pct = trade_value / portfolio_value
            if position_pct > self.max_position_size:
                print(f"⚠️ Position size {position_pct:.1%} exceeds limit {self.max_position_size:.1%}")
                return False
        
        # Check daily loss limit
        if self.daily_pnl < -self.daily_loss_limit * portfolio_value:
            print(f"⚠️ Daily loss limit reached: {self.daily_pnl:.2f}")
            return False
        
        return True
    
    def execute_paper_trade(self, ticker: str, action: str, quantity: int, price: float) -> bool:
        """Execute a paper trade (simulation)"""
        
        if action == "BUY":
            cost = quantity * price
            if cost > self.cash_balance:
                print(f"❌ Insufficient funds for {ticker}: Need ${cost:.2f}, have ${self.cash_balance:.2f}")
                return False
            
            # Execute buy
            self.cash_balance -= cost
            if ticker in self.positions:
                self.positions[ticker]['quantity'] += quantity
                self.positions[ticker]['avg_price'] = (
                    (self.positions[ticker]['avg_price'] * (self.positions[ticker]['quantity'] - quantity) + 
                     price * quantity) / self.positions[ticker]['quantity']
                )
            else:
                self.positions[ticker] = {
                    'quantity': quantity,
                    'avg_price': price,
                    'value': quantity * price
                }
            
            print(f"✅ PAPER BUY: {quantity} shares of {ticker} at ${price:.2f}")
            
        elif action == "SELL":
            if ticker not in self.positions or self.positions[ticker]['quantity'] < quantity:
                print(f"❌ Insufficient shares to sell {ticker}: Need {quantity}, have {self.positions.get(ticker, {}).get('quantity', 0)}")
                return False
            
            # Execute sell
            proceeds = quantity * price
            self.cash_balance += proceeds
            self.positions[ticker]['quantity'] -= quantity
            
            if self.positions[ticker]['quantity'] == 0:
                del self.positions[ticker]
            
            print(f"✅ PAPER SELL: {quantity} shares of {ticker} at ${price:.2f}")
        
        return True
    
    def execute_live_trade(self, ticker: str, action: str, quantity: int, price: float) -> bool:
        """
        Execute a live trade through broker API
        ⚠️ THIS WOULD CONNECT TO YOUR ACTUAL BROKER
        """
        
        print(f"🚨 LIVE TRADING NOT IMPLEMENTED FOR SAFETY")
        print(f"   To enable live trading, you need to:")
        print(f"   1. Choose a broker (Alpaca, Interactive Brokers, TD Ameritrade, etc.)")
        print(f"   2. Get API credentials")
        print(f"   3. Implement broker-specific API calls")
        print(f"   4. Add extensive testing and error handling")
        print(f"   5. Start with very small amounts!")
        
        return False
    
    def get_ai_recommendation(self, ticker: str) -> Dict:
        """Get AI recommendation for a specific ticker"""
        try:
            prediction = self.agent.run_live_prediction(ticker)
            return prediction
        except Exception as e:
            print(f"❌ Error getting AI prediction for {ticker}: {e}")
            return {}
    
    def calculate_trade_size(self, ticker: str, prediction: Dict, current_price: float) -> int:
        """Calculate appropriate trade size based on AI confidence and risk limits"""
        
        if not prediction:
            return 0
        
        action = prediction['action_type']
        position_size = prediction['position_size']
        
        if action == "HOLD":
            return 0
        
        # Calculate portfolio value
        portfolio_value = self.cash_balance + sum(pos['value'] for pos in self.positions.values())
        
        # Calculate max trade value based on position size and limits
        ai_suggested_value = portfolio_value * position_size
        max_allowed_value = portfolio_value * self.max_position_size
        
        trade_value = min(ai_suggested_value, max_allowed_value)
        
        if action == "BUY":
            quantity = int(trade_value / current_price)
            # Make sure we don't exceed cash balance
            max_affordable = int(self.cash_balance / current_price)
            quantity = min(quantity, max_affordable)
            
        elif action == "SELL":
            current_position = self.positions.get(ticker, {}).get('quantity', 0)
            suggested_sell = int(current_position * position_size)
            quantity = min(suggested_sell, current_position)
        
        return max(0, quantity)  # Ensure non-negative
    
    def process_trading_signals(self, tickers: List[str]):
        """Process AI trading signals for multiple tickers"""
        
        print(f"\n🔄 Processing trading signals for {len(tickers)} tickers...")
        print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        
        for ticker in tickers:
            try:
                # Get current price
                current_price = self.get_real_time_price(ticker)
                if not current_price:
                    continue
                
                # Get AI recommendation
                prediction = self.get_ai_recommendation(ticker)
                if not prediction:
                    continue
                
                action = prediction['action_type']
                confidence = prediction['position_size']
                
                print(f"\n📊 {ticker} Analysis:")
                print(f"   Current Price: ${current_price:.2f}")
                print(f"   AI Recommendation: {action}")
                print(f"   Confidence/Position Size: {confidence:.1%}")
                
                if action == "HOLD":
                    print(f"   ⏸️ No action required")
                    continue
                
                # Calculate trade size
                quantity = self.calculate_trade_size(ticker, prediction, current_price)
                
                if quantity == 0:
                    print(f"   ❌ Trade size too small or no funds available")
                    continue
                
                # Check safety limits
                if not self.check_safety_limits(ticker, action, quantity, current_price):
                    continue
                
                # Show trade proposal
                trade_value = quantity * current_price
                print(f"\n💡 TRADE PROPOSAL:")
                print(f"   Action: {action}")
                print(f"   Quantity: {quantity} shares")
                print(f"   Price: ${current_price:.2f}")
                print(f"   Total Value: ${trade_value:.2f}")
                print(f"   AI Confidence: {confidence:.1%}")
                
                # Manual approval if required
                if self.require_manual_approval:
                    approval = input(f"   Approve this trade? (y/n): ").strip().lower()
                    if approval != 'y':
                        print(f"   ❌ Trade rejected by user")
                        continue
                
                # Execute trade
                if self.paper_trading:
                    success = self.execute_paper_trade(ticker, action, quantity, current_price)
                else:
                    success = self.execute_live_trade(ticker, action, quantity, current_price)
                
                if success:
                    # Log the trade
                    trade_record = {
                        'timestamp': datetime.now().isoformat(),
                        'ticker': ticker,
                        'action': action,
                        'quantity': quantity,
                        'price': current_price,
                        'value': trade_value,
                        'ai_confidence': confidence,
                        'paper_trade': self.paper_trading
                    }
                    self.trade_log.append(trade_record)
                    self.last_trade_time[ticker] = time.time()
                    self.trades_today += 1
                    
                    print(f"   ✅ Trade executed successfully")
                
            except Exception as e:
                print(f"❌ Error processing {ticker}: {e}")
        
        # Update portfolio values
        self.update_portfolio_values()
        self.print_portfolio_summary()
    
    def update_portfolio_values(self):
        """Update current portfolio values"""
        for ticker in self.positions:
            current_price = self.get_real_time_price(ticker)
            if current_price:
                self.positions[ticker]['value'] = self.positions[ticker]['quantity'] * current_price
    
    def print_portfolio_summary(self):
        """Print current portfolio status"""
        total_value = self.cash_balance + sum(pos['value'] for pos in self.positions.values())
        
        print(f"\n💼 PORTFOLIO SUMMARY:")
        print(f"   Cash Balance: ${self.cash_balance:,.2f}")
        print(f"   Total Portfolio Value: ${total_value:,.2f}")
        print(f"   Daily P&L: ${self.daily_pnl:,.2f}")
        print(f"   Trades Today: {self.trades_today}")
        
        if self.positions:
            print(f"\n📈 CURRENT POSITIONS:")
            for ticker, pos in self.positions.items():
                pnl = pos['value'] - (pos['quantity'] * pos['avg_price'])
                pnl_pct = (pnl / (pos['quantity'] * pos['avg_price'])) * 100
                print(f"   {ticker}: {pos['quantity']} shares @ ${pos['avg_price']:.2f} avg")
                print(f"           Current value: ${pos['value']:.2f} (P&L: {pnl:+.2f} / {pnl_pct:+.1f}%)")
    
    def save_trading_log(self, filename: str = "trading_log.json"):
        """Save trading log to file"""
        with open(filename, 'w') as f:
            json.dump({
                'trades': self.trade_log,
                'portfolio': self.positions,
                'cash_balance': self.cash_balance,
                'daily_pnl': self.daily_pnl,
                'paper_trading': self.paper_trading
            }, f, indent=2)
        print(f"💾 Trading log saved to {filename}")

class AutoTradingBot:
    """Automated trading bot that runs continuously"""
    
    def __init__(self, trading_manager: LiveTradingManager):
        self.trading_manager = trading_manager
        self.running = False
        
    def start_auto_trading(self, 
                          tickers: List[str], 
                          check_interval: int = 300,  # 5 minutes
                          trading_hours_only: bool = True):
        """Start automated trading loop"""
        
        print(f"🤖 Starting Auto Trading Bot")
        print(f"   Tickers: {tickers}")
        print(f"   Check interval: {check_interval} seconds")
        print(f"   Trading hours only: {trading_hours_only}")
        print(f"   Press Ctrl+C to stop")
        
        self.running = True
        
        try:
            while self.running:
                current_time = datetime.now()
                
                # Check if in trading hours (9:30 AM - 4:00 PM ET)
                if trading_hours_only:
                    if not (9.5 <= current_time.hour + current_time.minute/60 <= 16):
                        print(f"⏰ Outside trading hours. Waiting...")
                        time.sleep(60)  # Check every minute
                        continue
                
                # Process trading signals
                self.trading_manager.process_trading_signals(tickers)
                
                # Wait for next check
                print(f"\n⏰ Next check in {check_interval} seconds...")
                time.sleep(check_interval)
                
        except KeyboardInterrupt:
            print(f"\n🛑 Auto trading stopped by user")
            self.running = False
        except Exception as e:
            print(f"\n❌ Auto trading error: {e}")
            self.running = False
        
        # Save final state
        self.trading_manager.save_trading_log()

def main():
    """Main function for live trading setup"""
    
    print("🚀 AI Stock Trading - Live Trading Integration")
    print("=" * 60)
    
    # Safety warning
    print("⚠️  IMPORTANT SAFETY WARNING:")
    print("   This system can execute real trades with real money!")
    print("   Always start with paper trading and small amounts.")
    print("   Past performance does not guarantee future results.")
    print("   You can lose money. Trade responsibly!")
    print()
    
    # Configuration
    print("📋 Trading Configuration:")
    print("1. Paper Trading (Recommended)")
    print("2. Live Trading (Advanced users only)")
    
    mode = input("Choose mode (1 or 2): ").strip()
    
    if mode == "2":
        print("\n🚨 LIVE TRADING SELECTED")
        confirm = input("Are you sure? This uses real money! (type 'YES' to confirm): ")
        if confirm != "YES":
            print("❌ Live trading cancelled")
            return
        paper_trading = False
    else:
        paper_trading = True
    
    # Initialize trading manager
    manager = LiveTradingManager(
        paper_trading=paper_trading,
        max_position_size=0.05,  # 5% max per stock
        daily_loss_limit=0.02,   # 2% daily loss limit
        require_manual_approval=True
    )
    
    # Select stocks to trade
    available_tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]
    print(f"\n📈 Available tickers: {available_tickers}")
    
    selected = input("Enter tickers to trade (comma-separated) or 'all': ").strip()
    if selected.lower() == 'all':
        tickers = available_tickers
    else:
        tickers = [t.strip().upper() for t in selected.split(',')]
    
    print(f"\n🎯 Selected tickers: {tickers}")
    
    # Choose execution mode
    print(f"\n🔧 Execution Mode:")
    print("1. Manual - Get signals and approve each trade")
    print("2. Auto - Run continuously (check every 5 minutes)")
    
    exec_mode = input("Choose execution mode (1 or 2): ").strip()
    
    if exec_mode == "2":
        # Auto trading
        bot = AutoTradingBot(manager)
        bot.start_auto_trading(tickers, check_interval=300)
    else:
        # Manual trading
        print(f"\n🔄 Manual Trading Mode")
        print("Press Enter to get new signals, or 'quit' to exit")
        
        while True:
            user_input = input("\nPress Enter for signals (or 'quit'): ").strip()
            if user_input.lower() == 'quit':
                break
            
            manager.process_trading_signals(tickers)
        
        manager.save_trading_log()
    
    print(f"\n✅ Trading session completed!")

if __name__ == "__main__":
    main()
