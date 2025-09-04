#!/usr/bin/env python3
"""
Enhanced Trading Environment for the RL Agent
"""

import gymnasium as gym
import numpy as np
import pandas as pd
from typing import Dict, List, Tuple, Optional, Any
import pickle
from data_processor import StockDataProcessor

class StockTradingEnv(gym.Env):
    """Enhanced Stock Trading Environment for Reinforcement Learning"""
    
    def __init__(
        self,
        tickers: List[str],
        initial_balance: float = 10000,
        transaction_cost: float = 0.001,
        max_position_size: float = 1.0,
        lookback_window: int = 60,
        reward_type: str = "return"
    ):
        super(StockTradingEnv, self).__init__()
        
        self.tickers = tickers
        self.initial_balance = initial_balance
        self.transaction_cost = transaction_cost
        self.max_position_size = max_position_size
        self.lookback_window = lookback_window
        self.reward_type = reward_type
        
        # Initialize data processor
        self.data_processor = StockDataProcessor(tickers)
        
        # State variables
        self.reset_state()
        
        # Action space: [action_type, position_size]
        # action_type: 0=Hold, 1=Buy, 2=Sell
        # position_size: continuous [0, 1]
        self.action_space = gym.spaces.Box(
            low=np.array([0, 0]), 
            high=np.array([2, 1]), 
            dtype=np.float32
        )
        
        # Observation space will be set after data loading
        self.observation_space = None
        
    def reset_state(self):
        """Reset environment state"""
        self.balance = self.initial_balance
        self.positions = {ticker: 0 for ticker in self.tickers}
        self.portfolio_value = self.initial_balance
        self.current_step = 0
        self.current_ticker_idx = 0
        self.done = False
        self.trades_history = []
        self.portfolio_history = []
        
    def load_data(self, data_dict: Optional[Dict] = None):
        """Load and prepare data for trading"""
        if data_dict is None:
            print("📊 Loading fresh data...")
            self.data_processor.download_data()
            self.data_processor.process_all_data()
        else:
            print("📂 Using provided data...")
            self.data_processor.processed_data = data_dict
            
        # Prepare data for each ticker
        self.ticker_data = {}
        self.ticker_sequences = {}
        
        for ticker in self.tickers:
            if ticker in self.data_processor.processed_data:
                sequences, data = self.data_processor.prepare_model_data(
                    ticker, self.lookback_window
                )
                self.ticker_sequences[ticker] = sequences
                self.ticker_data[ticker] = data
                
        # Set observation space based on data
        if self.ticker_sequences:
            sample_seq = list(self.ticker_sequences.values())[0]
            if len(sample_seq) > 0:
                # Features from flattened lookback window + portfolio state
                flattened_features = sample_seq[0].shape[0] * sample_seq[0].shape[1]
                portfolio_features = 8  # balance, position, portfolio_value, returns, position_value, price, trades, steps
                
                self.observation_space = gym.spaces.Box(
                    low=-np.inf,
                    high=np.inf,
                    shape=(flattened_features + portfolio_features,),
                    dtype=np.float32
                )
                
        print(f"✅ Data loaded for {len(self.ticker_data)} tickers")
        
    def get_current_observation(self) -> np.ndarray:
        """Get current observation for the agent"""
        current_ticker = self.tickers[self.current_ticker_idx]
        
        if current_ticker not in self.ticker_sequences:
            return np.zeros(self.observation_space.shape)
            
        sequences = self.ticker_sequences[current_ticker]
        
        if self.current_step >= len(sequences):
            return np.zeros(self.observation_space.shape)
            
        # Get market features (flattened lookback window)
        market_features = sequences[self.current_step].flatten()
        
        # Get portfolio features
        current_position = self.positions[current_ticker]
        current_price = self.get_current_price(current_ticker)
        position_value = current_position * current_price if current_price else 0
        
        portfolio_features = np.array([
            self.balance / self.initial_balance,  # Normalized balance
            current_position / 100,  # Normalized position (assuming max 100 shares)
            self.portfolio_value / self.initial_balance,  # Normalized portfolio value
            (self.portfolio_value - self.initial_balance) / self.initial_balance,  # Returns
            position_value / self.initial_balance,  # Normalized position value
            current_price / 100 if current_price else 0,  # Normalized current price
            len(self.trades_history) / 100,  # Normalized trade count
            self.current_step / 1000  # Normalized step count
        ])
        
        # Combine features
        observation = np.concatenate([market_features, portfolio_features])
        
        return observation.astype(np.float32)
    
    def get_current_price(self, ticker: str) -> float:
        """Get current price for a ticker"""
        if ticker not in self.ticker_data:
            return 0.0
            
        data = self.ticker_data[ticker]
        if self.current_step >= len(data):
            return 0.0
            
        return float(data.iloc[self.current_step]['Close'])
    
    def execute_trade(self, action: np.ndarray) -> Tuple[float, Dict]:
        """Execute a trading action"""
        action_type = int(action[0])
        position_size = float(np.clip(action[1], 0, 1))
        
        current_ticker = self.tickers[self.current_ticker_idx]
        current_price = self.get_current_price(current_ticker)
        
        if current_price <= 0:
            return 0.0, {"error": "Invalid price"}
            
        trade_info = {
            "ticker": current_ticker,
            "action_type": action_type,
            "position_size": position_size,
            "price": current_price,
            "step": self.current_step
        }
        
        reward = 0.0
        
        if action_type == 1:  # Buy
            max_shares = (self.balance * position_size * self.max_position_size) // current_price
            if max_shares > 0:
                cost = max_shares * current_price * (1 + self.transaction_cost)
                if cost <= self.balance:
                    self.positions[current_ticker] += max_shares
                    self.balance -= cost
                    trade_info["shares"] = max_shares
                    trade_info["cost"] = cost
                    reward = -self.transaction_cost  # Penalty for trading
                    
        elif action_type == 2:  # Sell
            current_position = self.positions[current_ticker]
            shares_to_sell = int(current_position * position_size)
            if shares_to_sell > 0:
                proceeds = shares_to_sell * current_price * (1 - self.transaction_cost)
                self.positions[current_ticker] -= shares_to_sell
                self.balance += proceeds
                trade_info["shares"] = -shares_to_sell
                trade_info["proceeds"] = proceeds
                reward = -self.transaction_cost  # Penalty for trading
                
        # Calculate portfolio value
        portfolio_value = self.balance
        for ticker in self.tickers:
            price = self.get_current_price(ticker)
            portfolio_value += self.positions[ticker] * price
            
        # Calculate reward based on portfolio change
        if self.reward_type == "return":
            if self.portfolio_value > 0:
                reward += (portfolio_value - self.portfolio_value) / self.portfolio_value
                
        self.portfolio_value = portfolio_value
        self.trades_history.append(trade_info)
        
        return reward, trade_info
    
    def step(self, action: np.ndarray) -> Tuple[np.ndarray, float, bool, bool, Dict]:
        """Execute one step in the environment"""
        if self.done:
            return self.get_current_observation(), 0.0, True, False, {}
            
        # Execute trade
        reward, trade_info = self.execute_trade(action)
        
        # Move to next step
        self.current_step += 1
        
        # Check if we need to switch to next ticker or end episode
        current_ticker = self.tickers[self.current_ticker_idx]
        if current_ticker in self.ticker_data:
            if self.current_step >= len(self.ticker_data[current_ticker]):
                self.current_ticker_idx += 1
                self.current_step = 0
                
        # Check if episode is done
        if self.current_ticker_idx >= len(self.tickers):
            self.done = True
            
        # Record portfolio value
        self.portfolio_history.append({
            "step": len(self.portfolio_history),
            "portfolio_value": self.portfolio_value,
            "balance": self.balance,
            "positions": self.positions.copy()
        })
        
        observation = self.get_current_observation()
        
        return observation, reward, self.done, False, trade_info
    
    def reset(self, seed: Optional[int] = None) -> Tuple[np.ndarray, Dict]:
        """Reset the environment"""
        if seed is not None:
            np.random.seed(seed)
            
        self.reset_state()
        
        # Shuffle tickers for variety
        np.random.shuffle(self.tickers)
        
        observation = self.get_current_observation()
        
        return observation, {}
    
    def get_portfolio_stats(self) -> Dict:
        """Calculate portfolio performance statistics"""
        if not self.portfolio_history:
            return {}
            
        values = [p["portfolio_value"] for p in self.portfolio_history]
        returns = np.diff(values) / values[:-1]
        
        total_return = (self.portfolio_value - self.initial_balance) / self.initial_balance
        
        stats = {
            "total_return": total_return,
            "final_portfolio_value": self.portfolio_value,
            "total_trades": len(self.trades_history),
            "max_portfolio_value": max(values) if values else 0,
            "min_portfolio_value": min(values) if values else 0,
        }
        
        if len(returns) > 0:
            stats.update({
                "sharpe_ratio": np.mean(returns) / np.std(returns) if np.std(returns) > 0 else 0,
                "volatility": np.std(returns),
                "max_drawdown": self._calculate_max_drawdown(values)
            })
            
        return stats
    
    def _calculate_max_drawdown(self, values: List[float]) -> float:
        """Calculate maximum drawdown"""
        if not values:
            return 0.0
            
        peak = values[0]
        max_dd = 0.0
        
        for value in values:
            if value > peak:
                peak = value
            dd = (peak - value) / peak
            if dd > max_dd:
                max_dd = dd
                
        return max_dd

if __name__ == "__main__":
    # Example usage
    tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
    env = StockTradingEnv(tickers)
    env.load_data()
    
    obs, info = env.reset()
    print(f"🎯 Environment initialized with observation shape: {obs.shape}")
    
    # Test a few random actions
    for i in range(5):
        action = env.action_space.sample()
        obs, reward, done, truncated, info = env.step(action)
        print(f"Step {i+1}: Action {action}, Reward {reward:.4f}, Done {done}")
        
        if done:
            break
            
    stats = env.get_portfolio_stats()
    print(f"\n📊 Portfolio Stats: {stats}")
