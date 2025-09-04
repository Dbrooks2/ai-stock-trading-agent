#!/usr/bin/env python3
"""
Main script to run the Stock Trading RL Agent
"""

import os
import json
import pickle
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from stable_baselines3 import PPO
from typing import Dict, List, Optional
import warnings
warnings.filterwarnings('ignore')

from data_processor import StockDataProcessor
from trading_environment import StockTradingEnv

class StockTradingAgent:
    """Main class to run the stock trading RL agent"""
    
    def __init__(self, model_path: str = "models/final_model.zip", config_path: str = "models/config.json"):
        self.model_path = model_path
        self.config_path = config_path
        self.config = self.load_config()
        self.model = None
        self.scaler = None
        self.env = None
        
    def load_config(self) -> Dict:
        """Load configuration from JSON file"""
        try:
            with open(self.config_path, 'r') as f:
                config = json.load(f)
            print("✅ Configuration loaded successfully")
            return config
        except FileNotFoundError:
            print(f"❌ Config file not found: {self.config_path}")
            # Return default config
            return {
                "data": {
                    "tickers": ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"],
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
    
    def load_model(self):
        """Load the trained PPO model"""
        try:
            self.model = PPO.load(self.model_path)
            print(f"✅ Model loaded from {self.model_path}")
        except Exception as e:
            print(f"❌ Error loading model: {e}")
            return False
        return True
    
    def load_scaler(self, scaler_path: str = "models/scaler.pkl"):
        """Load the data scaler"""
        try:
            with open(scaler_path, 'rb') as f:
                self.scaler = pickle.load(f)
            print(f"✅ Scaler loaded from {scaler_path}")
        except Exception as e:
            print(f"❌ Error loading scaler: {e}")
            self.scaler = None
    
    def setup_environment(self):
        """Setup the trading environment"""
        env_config = self.config["environment"]
        data_config = self.config["data"]
        
        self.env = StockTradingEnv(
            tickers=data_config["tickers"],
            initial_balance=env_config["initial_balance"],
            transaction_cost=env_config["transaction_cost"],
            max_position_size=env_config["max_position_size"],
            lookback_window=env_config["lookback_window"]
        )
        
        print("🏗️ Environment setup complete")
        
    def run_backtest(self, num_episodes: int = 1) -> Dict:
        """Run backtesting with the trained model"""
        if not self.model or not self.env:
            print("❌ Model or environment not initialized")
            return {}
        
        print(f"🚀 Starting backtest with {num_episodes} episode(s)...")
        
        # Load data
        self.env.load_data()
        
        results = []
        
        for episode in range(num_episodes):
            print(f"\n📈 Episode {episode + 1}/{num_episodes}")
            
            obs, info = self.env.reset(seed=42 + episode)
            done = False
            total_reward = 0
            steps = 0
            
            while not done:
                # Get action from model
                action, _states = self.model.predict(obs, deterministic=True)
                
                # Execute action
                obs, reward, done, truncated, info = self.env.step(action)
                
                total_reward += reward
                steps += 1
                
                # Print progress every 100 steps
                if steps % 100 == 0:
                    print(f"  Step {steps}, Portfolio Value: ${self.env.portfolio_value:,.2f}")
            
            # Get episode stats
            stats = self.env.get_portfolio_stats()
            stats['episode'] = episode + 1
            stats['total_reward'] = total_reward
            stats['steps'] = steps
            
            results.append(stats)
            
            print(f"📊 Episode {episode + 1} Results:")
            print(f"  Total Return: {stats.get('total_return', 0)*100:.2f}%")
            print(f"  Final Portfolio Value: ${stats.get('final_portfolio_value', 0):,.2f}")
            print(f"  Total Trades: {stats.get('total_trades', 0)}")
            print(f"  Sharpe Ratio: {stats.get('sharpe_ratio', 0):.3f}")
        
        return results
    
    def run_live_prediction(self, ticker: str) -> Dict:
        """Run live prediction for a single ticker"""
        if not self.model:
            print("❌ Model not loaded")
            return {}
        
        print(f"📊 Getting live prediction for {ticker}...")
        
        # Create data processor for single ticker
        processor = StockDataProcessor([ticker], period="2y")
        processor.download_data()
        processor.process_all_data()
        
        if ticker not in processor.processed_data:
            print(f"❌ No data available for {ticker}")
            return {}
        
        # Get latest data
        sequences, data = processor.prepare_model_data(ticker, self.config["environment"]["lookback_window"])
        
        if len(sequences) == 0:
            print(f"❌ Insufficient data for {ticker}")
            return {}
        
        # Get latest observation (last sequence)
        latest_obs = sequences[-1].flatten()
        
        # Get current price first
        current_price = float(data.iloc[-1]['Close'])
        
        # Add dummy portfolio features for prediction
        portfolio_features = np.array([1.0, 0.0, 1.0, 0.0, 0.0, current_price/100, 0.0, 0.0])  # neutral portfolio state
        obs = np.concatenate([latest_obs, portfolio_features]).astype(np.float32)
        
        # Get prediction
        action, _states = self.model.predict(obs, deterministic=True)
        
        action_type = int(action[0])
        position_size = float(action[1])
        
        action_names = ["HOLD", "BUY", "SELL"]
        
        result = {
            "ticker": ticker,
            "current_price": current_price,
            "action_type": action_names[action_type],
            "position_size": position_size,
            "confidence": position_size,
            "raw_action": action.tolist()
        }
        
        print(f"🎯 Prediction for {ticker}:")
        print(f"  Current Price: ${current_price:.2f}")
        print(f"  Recommended Action: {action_names[action_type]}")
        print(f"  Position Size: {position_size:.2%}")
        
        return result
    
    def plot_portfolio_performance(self, results: List[Dict]):
        """Plot portfolio performance"""
        if not results or not self.env:
            print("❌ No results to plot")
            return
        
        try:
            plt.figure(figsize=(12, 8))
            
            # Plot portfolio value over time
            portfolio_history = self.env.portfolio_history
            if portfolio_history:
                steps = [p["step"] for p in portfolio_history]
                values = [p["portfolio_value"] for p in portfolio_history]
                
                plt.subplot(2, 1, 1)
                plt.plot(steps, values, 'b-', linewidth=2)
                plt.axhline(y=self.env.initial_balance, color='r', linestyle='--', alpha=0.7, label='Initial Balance')
                plt.title('Portfolio Value Over Time')
                plt.xlabel('Steps')
                plt.ylabel('Portfolio Value ($)')
                plt.legend()
                plt.grid(True, alpha=0.3)
                
                # Plot returns
                returns = [(v - self.env.initial_balance) / self.env.initial_balance * 100 for v in values]
                plt.subplot(2, 1, 2)
                plt.plot(steps, returns, 'g-', linewidth=2)
                plt.axhline(y=0, color='r', linestyle='--', alpha=0.7)
                plt.title('Portfolio Returns (%)')
                plt.xlabel('Steps')
                plt.ylabel('Returns (%)')
                plt.grid(True, alpha=0.3)
                
            plt.tight_layout()
            plt.savefig('portfolio_performance.png', dpi=300, bbox_inches='tight')
            plt.show()
            print("📊 Portfolio performance chart saved as 'portfolio_performance.png'")
            
        except Exception as e:
            print(f"❌ Error plotting results: {e}")
    
    def run_predictions_for_all_tickers(self) -> List[Dict]:
        """Run predictions for all configured tickers"""
        tickers = self.config["data"]["tickers"]
        predictions = []
        
        print(f"🔮 Running predictions for {len(tickers)} tickers...")
        
        for ticker in tickers:
            try:
                prediction = self.run_live_prediction(ticker)
                if prediction:
                    predictions.append(prediction)
            except Exception as e:
                print(f"❌ Error predicting {ticker}: {e}")
        
        return predictions
    
    def save_results(self, results: List[Dict], filename: str = "trading_results.json"):
        """Save results to JSON file"""
        try:
            with open(filename, 'w') as f:
                json.dump(results, f, indent=2, default=str)
            print(f"💾 Results saved to {filename}")
        except Exception as e:
            print(f"❌ Error saving results: {e}")

def main():
    """Main function to run the trading agent"""
    print("🤖 Stock Trading RL Agent")
    print("=" * 50)
    
    # Initialize agent
    agent = StockTradingAgent()
    
    # Load model and setup
    if not agent.load_model():
        return
    
    agent.load_scaler()
    agent.setup_environment()
    
    print("\n🎯 Choose an option:")
    print("1. Run Backtest")
    print("2. Get Live Predictions")
    print("3. Both")
    
    try:
        choice = input("\nEnter your choice (1-3): ").strip()
        
        if choice in ['1', '3']:
            print("\n" + "="*50)
            print("🔄 BACKTESTING")
            print("="*50)
            backtest_results = agent.run_backtest(num_episodes=1)
            if backtest_results:
                agent.plot_portfolio_performance(backtest_results)
                agent.save_results(backtest_results, "backtest_results.json")
        
        if choice in ['2', '3']:
            print("\n" + "="*50)
            print("🔮 LIVE PREDICTIONS")
            print("="*50)
            predictions = agent.run_predictions_for_all_tickers()
            if predictions:
                agent.save_results(predictions, "live_predictions.json")
                
                print(f"\n📋 Summary of Predictions:")
                for pred in predictions:
                    print(f"  {pred['ticker']}: {pred['action_type']} ({pred['position_size']:.1%})")
        
        print("\n✅ Trading agent execution completed!")
        
    except KeyboardInterrupt:
        print("\n⏹️ Execution interrupted by user")
    except Exception as e:
        print(f"\n❌ Error during execution: {e}")

if __name__ == "__main__":
    main()
