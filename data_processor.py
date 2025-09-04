#!/usr/bin/env python3
"""
Stock Data Processor for the RL Trading Agent
Enhanced environment and stock data processor automated classes
"""

import yfinance as yf
import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import pickle
from typing import List, Dict, Tuple, Optional
import warnings
warnings.filterwarnings('ignore')

class StockDataProcessor:
    """Enhanced stock data processor for preparing trading data"""
    
    def __init__(self, tickers: List[str], period: str = "5y", interval: str = "1d"):
        self.tickers = tickers
        self.period = period
        self.interval = interval
        self.data = {}
        self.processed_data = {}
        
    def download_data(self) -> Dict[str, pd.DataFrame]:
        """Download stock data for all tickers"""
        print("📊 Downloading stock data...")
        
        for ticker in self.tickers:
            try:
                print(f"  Downloading {ticker}...")
                stock = yf.Ticker(ticker)
                data = stock.history(period=self.period, interval=self.interval)
                
                if not data.empty:
                    self.data[ticker] = data
                    print(f"  ✅ {ticker}: {len(data)} records")
                else:
                    print(f"  ❌ {ticker}: No data found")
                    
            except Exception as e:
                print(f"  ❌ {ticker}: Error downloading - {e}")
                
        return self.data
    
    def calculate_technical_indicators(self, data: pd.DataFrame) -> pd.DataFrame:
        """Calculate technical indicators for a stock"""
        df = data.copy()
        
        # Moving Averages (multiple timeframes)
        df['SMA_5'] = df['Close'].rolling(window=5).mean()
        df['SMA_10'] = df['Close'].rolling(window=10).mean()
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        df['SMA_100'] = df['Close'].rolling(window=100).mean()
        df['SMA_200'] = df['Close'].rolling(window=200).mean()
        
        df['EMA_5'] = df['Close'].ewm(span=5).mean()
        df['EMA_10'] = df['Close'].ewm(span=10).mean()
        df['EMA_12'] = df['Close'].ewm(span=12).mean()
        df['EMA_26'] = df['Close'].ewm(span=26).mean()
        df['EMA_50'] = df['Close'].ewm(span=50).mean()
        
        # MACD family
        df['MACD'] = df['EMA_12'] - df['EMA_26']
        df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
        
        # RSI (multiple periods)
        for period in [7, 14, 21]:
            delta = df['Close'].diff()
            gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
            loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
            rs = gain / loss
            df[f'RSI_{period}'] = 100 - (100 / (1 + rs))
        
        # Bollinger Bands (multiple periods)
        for period in [10, 20]:
            bb_middle = df['Close'].rolling(window=period).mean()
            bb_std = df['Close'].rolling(window=period).std()
            df[f'BB_Upper_{period}'] = bb_middle + (bb_std * 2)
            df[f'BB_Lower_{period}'] = bb_middle - (bb_std * 2)
            df[f'BB_Width_{period}'] = df[f'BB_Upper_{period}'] - df[f'BB_Lower_{period}']
            df[f'BB_Position_{period}'] = (df['Close'] - df[f'BB_Lower_{period}']) / df[f'BB_Width_{period}']
        
        # Stochastic Oscillator
        low_14 = df['Low'].rolling(window=14).min()
        high_14 = df['High'].rolling(window=14).max()
        df['Stoch_K'] = 100 * ((df['Close'] - low_14) / (high_14 - low_14))
        df['Stoch_D'] = df['Stoch_K'].rolling(window=3).mean()
        
        # Williams %R
        df['Williams_R'] = -100 * ((high_14 - df['Close']) / (high_14 - low_14))
        
        # Commodity Channel Index (CCI)
        tp = (df['High'] + df['Low'] + df['Close']) / 3
        sma_tp = tp.rolling(window=20).mean()
        mad = tp.rolling(window=20).apply(lambda x: np.abs(x - x.mean()).mean())
        df['CCI'] = (tp - sma_tp) / (0.015 * mad)
        
        # Average True Range (ATR)
        high_low = df['High'] - df['Low']
        high_close = np.abs(df['High'] - df['Close'].shift())
        low_close = np.abs(df['Low'] - df['Close'].shift())
        tr = np.maximum(high_low, np.maximum(high_close, low_close))
        df['ATR'] = tr.rolling(window=14).mean()
        
        # Volatility measures
        df['Volatility_10'] = df['Close'].rolling(window=10).std()
        df['Volatility_20'] = df['Close'].rolling(window=20).std()
        df['Volatility_50'] = df['Close'].rolling(window=50).std()
        
        # Price changes (multiple periods)
        df['Price_Change_1d'] = df['Close'].pct_change(1)
        df['Price_Change_3d'] = df['Close'].pct_change(3)
        df['Price_Change_5d'] = df['Close'].pct_change(5)
        df['Price_Change_10d'] = df['Close'].pct_change(10)
        df['Price_Change_20d'] = df['Close'].pct_change(20)
        
        # Volume indicators
        df['Volume_SMA_10'] = df['Volume'].rolling(window=10).mean()
        df['Volume_SMA_20'] = df['Volume'].rolling(window=20).mean()
        df['Volume_Ratio_10'] = df['Volume'] / df['Volume_SMA_10']
        df['Volume_Ratio_20'] = df['Volume'] / df['Volume_SMA_20']
        
        # On Balance Volume (OBV)
        df['OBV'] = (np.sign(df['Close'].diff()) * df['Volume']).fillna(0).cumsum()
        
        # Money Flow Index (MFI)
        typical_price = (df['High'] + df['Low'] + df['Close']) / 3
        money_flow = typical_price * df['Volume']
        positive_flow = money_flow.where(typical_price.diff() > 0, 0).rolling(window=14).sum()
        negative_flow = money_flow.where(typical_price.diff() < 0, 0).rolling(window=14).sum()
        mfi_ratio = positive_flow / negative_flow
        df['MFI'] = 100 - (100 / (1 + mfi_ratio))
        
        # Additional price ratios
        df['High_Low_Ratio'] = df['High'] / df['Low']
        df['Close_Open_Ratio'] = df['Close'] / df['Open']
        
        # Additional features to match model requirements
        df['Price_Range'] = (df['High'] - df['Low']) / df['Close']
        df['Volume_Price_Trend'] = df['Volume'] * df['Price_Change_1d']
        
        return df
    
    def process_all_data(self) -> Dict[str, pd.DataFrame]:
        """Process all downloaded stock data"""
        print("🔧 Processing stock data and calculating indicators...")
        
        if not self.data:
            self.download_data()
            
        for ticker, data in self.data.items():
            print(f"  Processing {ticker}...")
            processed = self.calculate_technical_indicators(data)
            # Drop rows with NaN values (first 60 rows typically due to indicators)
            processed = processed.dropna()
            self.processed_data[ticker] = processed
            print(f"  ✅ {ticker}: {len(processed)} processed records")
            
        return self.processed_data
    
    def get_feature_columns(self) -> List[str]:
        """Get list of feature columns for the model"""
        return [
            # Basic OHLCV
            'Open', 'High', 'Low', 'Close', 'Volume',
            # Moving Averages
            'SMA_5', 'SMA_10', 'SMA_20', 'SMA_50', 'SMA_100', 'SMA_200',
            'EMA_5', 'EMA_10', 'EMA_12', 'EMA_26', 'EMA_50',
            # MACD
            'MACD', 'MACD_Signal', 'MACD_Histogram',
            # RSI
            'RSI_14',
            # Bollinger Bands
            'BB_Upper_10', 'BB_Lower_10', 'BB_Width_10', 'BB_Position_10',
            'BB_Upper_20', 'BB_Lower_20', 'BB_Width_20', 'BB_Position_20',
            # Stochastic
            'Stoch_K', 'Stoch_D',
            # Other oscillators
            'Williams_R', 'CCI', 'MFI',
            # Volatility
            'ATR', 'Volatility_10', 'Volatility_20', 'Volatility_50',
            # Price changes
            'Price_Change_1d', 'Price_Change_3d', 'Price_Change_5d', 
            'Price_Change_10d', 'Price_Change_20d',
            # Volume
            'Volume_SMA_10', 'Volume_SMA_20', 'Volume_Ratio_10', 'Volume_Ratio_20', 'OBV',
            # Price ratios
            'High_Low_Ratio', 'Close_Open_Ratio',
            # Additional features to match model requirements
            'Volume_Price_Trend'
        ]
    
    def prepare_model_data(self, ticker: str, lookback_window: int = 60) -> Tuple[np.ndarray, pd.DataFrame]:
        """Prepare data for the RL model with lookback window"""
        if ticker not in self.processed_data:
            raise ValueError(f"No processed data found for {ticker}")
            
        data = self.processed_data[ticker]
        feature_cols = self.get_feature_columns()
        
        # Get features that exist in the data
        available_features = [col for col in feature_cols if col in data.columns]
        
        features = data[available_features].values
        
        # Create sequences with lookback window
        sequences = []
        for i in range(lookback_window, len(features)):
            sequences.append(features[i-lookback_window:i])
            
        return np.array(sequences), data.iloc[lookback_window:]
    
    def save_processed_data(self, filepath: str = "processed_stock_data.pkl"):
        """Save processed data to file"""
        with open(filepath, 'wb') as f:
            pickle.dump({
                'processed_data': self.processed_data,
                'tickers': self.tickers,
                'feature_columns': self.get_feature_columns()
            }, f)
        print(f"💾 Processed data saved to {filepath}")
    
    def load_processed_data(self, filepath: str = "processed_stock_data.pkl"):
        """Load processed data from file"""
        try:
            with open(filepath, 'rb') as f:
                data_dict = pickle.load(f)
                self.processed_data = data_dict['processed_data']
                self.tickers = data_dict['tickers']
            print(f"📂 Processed data loaded from {filepath}")
        except FileNotFoundError:
            print(f"❌ File {filepath} not found")

if __name__ == "__main__":
    # Example usage
    tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA"]
    processor = StockDataProcessor(tickers)
    processor.download_data()
    processor.process_all_data()
    processor.save_processed_data()
    
    print("\n📊 Data Processing Summary:")
    for ticker, data in processor.processed_data.items():
        print(f"  {ticker}: {len(data)} records, {data.shape[1]} features")
