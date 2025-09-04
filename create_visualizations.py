#!/usr/bin/env python3
"""
Comprehensive visualization suite for the AI Trading Agent
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from data_processor import StockDataProcessor
from run_trading_agent import StockTradingAgent
import json
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Set style
plt.style.use('seaborn-v0_8')
sns.set_palette("husl")

class TradingVisualizer:
    """Create comprehensive visualizations for the trading agent"""
    
    def __init__(self):
        self.agent = StockTradingAgent()
        self.agent.load_model()
        self.agent.setup_environment()
        
    def create_technical_analysis_dashboard(self, ticker="AAPL", save_path="technical_dashboard.png"):
        """Create a comprehensive technical analysis dashboard"""
        print(f"📊 Creating technical analysis dashboard for {ticker}...")
        
        # Get data
        processor = StockDataProcessor([ticker], period="1y")
        processor.download_data()
        processor.process_all_data()
        
        if ticker not in processor.processed_data:
            print(f"❌ No data for {ticker}")
            return
            
        data = processor.processed_data[ticker]
        
        # Create figure with subplots
        fig = plt.figure(figsize=(24, 28))
        
        # 1. Price Chart with Moving Averages
        ax1 = plt.subplot(4, 2, 1)
        data['Close'].plot(ax=ax1, label='Close Price', linewidth=2, color='black')
        data['SMA_20'].plot(ax=ax1, label='SMA 20', alpha=0.8)
        data['SMA_50'].plot(ax=ax1, label='SMA 50', alpha=0.8)
        data['EMA_12'].plot(ax=ax1, label='EMA 12', alpha=0.8)
        data['EMA_26'].plot(ax=ax1, label='EMA 26', alpha=0.8)
        ax1.set_title(f'{ticker} - Price with Moving Averages', fontsize=14, fontweight='bold')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Bollinger Bands
        ax2 = plt.subplot(4, 2, 2)
        data['Close'].plot(ax=ax2, label='Close Price', color='black', linewidth=2)
        data['BB_Upper_20'].plot(ax=ax2, label='BB Upper', alpha=0.7, linestyle='--')
        data['BB_Lower_20'].plot(ax=ax2, label='BB Lower', alpha=0.7, linestyle='--')
        ax2.fill_between(data.index, data['BB_Upper_20'], data['BB_Lower_20'], alpha=0.1)
        ax2.set_title(f'{ticker} - Bollinger Bands (20)', fontsize=14, fontweight='bold')
        ax2.legend()
        ax2.grid(True, alpha=0.3)
        
        # 3. RSI
        ax3 = plt.subplot(4, 2, 3)
        data['RSI_14'].plot(ax=ax3, color='purple', linewidth=2)
        ax3.axhline(y=70, color='red', linestyle='--', alpha=0.7, label='Overbought (70)')
        ax3.axhline(y=30, color='green', linestyle='--', alpha=0.7, label='Oversold (30)')
        ax3.axhline(y=50, color='gray', linestyle='-', alpha=0.5, label='Neutral (50)')
        ax3.fill_between(data.index, 30, 70, alpha=0.1, color='gray')
        ax3.set_title(f'{ticker} - RSI (14)', fontsize=14, fontweight='bold')
        ax3.set_ylim(0, 100)
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. MACD
        ax4 = plt.subplot(4, 2, 4)
        data['MACD'].plot(ax=ax4, label='MACD', linewidth=2)
        data['MACD_Signal'].plot(ax=ax4, label='Signal', linewidth=2)
        macd_hist = ax4.bar(data.index, data['MACD_Histogram'], alpha=0.3, label='Histogram', width=1)
        # Color histogram bars
        for i, bar in enumerate(macd_hist):
            if data['MACD_Histogram'].iloc[i] >= 0:
                bar.set_color('green')
            else:
                bar.set_color('red')
        ax4.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax4.set_title(f'{ticker} - MACD', fontsize=14, fontweight='bold')
        ax4.legend()
        ax4.grid(True, alpha=0.3)
        
        # 5. Volume Analysis
        ax5 = plt.subplot(4, 2, 5)
        volume_colors = ['green' if data['Close'].iloc[i] > data['Close'].iloc[i-1] else 'red' 
                        for i in range(1, len(data))]
        volume_colors.insert(0, 'gray')  # First bar
        ax5.bar(data.index, data['Volume'], alpha=0.6, color=volume_colors)
        data['Volume_SMA_20'].plot(ax=ax5, color='orange', linewidth=2, label='Volume SMA 20')
        ax5.set_title(f'{ticker} - Volume Analysis', fontsize=14, fontweight='bold')
        ax5.legend()
        ax5.grid(True, alpha=0.3)
        
        # 6. Stochastic Oscillator
        ax6 = plt.subplot(4, 2, 6)
        data['Stoch_K'].plot(ax=ax6, label='%K', linewidth=2)
        data['Stoch_D'].plot(ax=ax6, label='%D', linewidth=2)
        ax6.axhline(y=80, color='red', linestyle='--', alpha=0.7, label='Overbought (80)')
        ax6.axhline(y=20, color='green', linestyle='--', alpha=0.7, label='Oversold (20)')
        ax6.fill_between(data.index, 20, 80, alpha=0.1, color='gray')
        ax6.set_title(f'{ticker} - Stochastic Oscillator', fontsize=14, fontweight='bold')
        ax6.set_ylim(0, 100)
        ax6.legend()
        ax6.grid(True, alpha=0.3)
        
        # 7. Additional Oscillators
        ax7 = plt.subplot(4, 2, 7)
        ax7_twin = ax7.twinx()
        data['Williams_R'].plot(ax=ax7, color='red', label='Williams %R', linewidth=2)
        data['CCI'].plot(ax=ax7_twin, color='blue', label='CCI', linewidth=2)
        ax7.set_ylabel('Williams %R', color='red')
        ax7_twin.set_ylabel('CCI', color='blue')
        ax7.axhline(y=-20, color='red', linestyle='--', alpha=0.5)
        ax7.axhline(y=-80, color='red', linestyle='--', alpha=0.5)
        ax7_twin.axhline(y=100, color='blue', linestyle='--', alpha=0.5)
        ax7_twin.axhline(y=-100, color='blue', linestyle='--', alpha=0.5)
        ax7.set_title(f'{ticker} - Williams %R & CCI', fontsize=14, fontweight='bold')
        ax7.grid(True, alpha=0.3)
        
        # 8. Volatility Indicators
        ax8 = plt.subplot(4, 2, 8)
        data['ATR'].plot(ax=ax8, label='ATR', linewidth=2)
        data['Volatility_20'].plot(ax=ax8, label='20-day Volatility', linewidth=2)
        data['BB_Width_20'].plot(ax=ax8, label='BB Width', linewidth=2)
        ax8.set_title(f'{ticker} - Volatility Indicators', fontsize=14, fontweight='bold')
        ax8.legend()
        ax8.grid(True, alpha=0.3)
        
        plt.suptitle(f'{ticker} - Comprehensive Technical Analysis Dashboard', 
                    fontsize=20, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0.02, 1, 0.96])  # Leave space for title
        plt.subplots_adjust(hspace=0.3, wspace=0.2)  # Add spacing between subplots
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.show()
        print(f"✅ Technical dashboard saved as {save_path}")
        
    def create_prediction_heatmap(self, save_path="prediction_heatmap.png"):
        """Create a heatmap of predictions across all tickers"""
        print("🔥 Creating prediction heatmap...")
        
        # Get predictions for all tickers
        predictions = self.agent.run_predictions_for_all_tickers()
        
        if not predictions:
            print("❌ No predictions available")
            return
            
        # Create heatmap data
        tickers = [p['ticker'] for p in predictions]
        actions = [p['action_type'] for p in predictions]
        position_sizes = [p['position_size'] for p in predictions]
        prices = [p['current_price'] for p in predictions]
        
        # Create action matrix (numerical)
        action_map = {'HOLD': 0, 'BUY': 1, 'SELL': -1}
        action_values = [action_map[action] for action in actions]
        
        # Create visualization
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(18, 12))
        
        # 1. Action Heatmap
        action_data = np.array(action_values).reshape(1, -1)
        im1 = ax1.imshow(action_data, cmap='RdYlGn', aspect='auto', vmin=-1, vmax=1)
        ax1.set_xticks(range(len(tickers)))
        ax1.set_xticklabels(tickers)
        ax1.set_yticks([0])
        ax1.set_yticklabels(['Action'])
        ax1.set_title('Trading Actions Heatmap', fontweight='bold')
        
        # Add text annotations
        for i, (ticker, action, value) in enumerate(zip(tickers, actions, action_values)):
            color = 'white' if abs(value) > 0.5 else 'black'
            ax1.text(i, 0, action, ha='center', va='center', color=color, fontweight='bold')
        
        plt.colorbar(im1, ax=ax1, label='Action Value')
        
        # 2. Position Size Heatmap
        size_data = np.array(position_sizes).reshape(1, -1)
        im2 = ax2.imshow(size_data, cmap='Blues', aspect='auto', vmin=0, vmax=1)
        ax2.set_xticks(range(len(tickers)))
        ax2.set_xticklabels(tickers)
        ax2.set_yticks([0])
        ax2.set_yticklabels(['Size'])
        ax2.set_title('Position Size Heatmap', fontweight='bold')
        
        # Add text annotations
        for i, (ticker, size) in enumerate(zip(tickers, position_sizes)):
            color = 'white' if size > 0.5 else 'black'
            ax2.text(i, 0, f'{size:.1%}', ha='center', va='center', color=color, fontweight='bold')
        
        plt.colorbar(im2, ax=ax2, label='Position Size')
        
        # 3. Price Bar Chart
        bars = ax3.bar(tickers, prices, color=['green' if a == 'BUY' else 'red' if a == 'SELL' else 'gray' 
                                              for a in actions])
        ax3.set_title('Current Prices with Actions', fontweight='bold')
        ax3.set_ylabel('Price ($)')
        plt.setp(ax3.get_xticklabels(), rotation=45, ha='right')
        
        # Add price labels on bars
        for bar, price in zip(bars, prices):
            height = bar.get_height()
            ax3.text(bar.get_x() + bar.get_width()/2., height,
                    f'${price:.2f}', ha='center', va='bottom', fontweight='bold')
        
        # 4. Action Distribution Pie Chart
        action_counts = pd.Series(actions).value_counts()
        colors = ['gray', 'green', 'red']
        ax4.pie(action_counts.values, labels=action_counts.index, autopct='%1.1f%%', 
                colors=colors[:len(action_counts)], startangle=90)
        ax4.set_title('Action Distribution', fontweight='bold')
        
        plt.suptitle('AI Trading Agent - Current Predictions Overview', 
                    fontsize=18, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0.02, 1, 0.95])
        plt.subplots_adjust(hspace=0.3, wspace=0.25)
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.show()
        print(f"✅ Prediction heatmap saved as {save_path}")
        
    def create_correlation_analysis(self, save_path="correlation_analysis.png"):
        """Create correlation analysis between different stocks and indicators"""
        print("🔗 Creating correlation analysis...")
        
        # Get data for all tickers (expanded list)
        tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX", "AMD", "CRM"]
        processor = StockDataProcessor(tickers, period="1y")
        processor.download_data()
        processor.process_all_data()
        
        # Combine price data
        price_data = pd.DataFrame()
        for ticker in tickers:
            if ticker in processor.processed_data:
                price_data[f'{ticker}_Close'] = processor.processed_data[ticker]['Close']
                price_data[f'{ticker}_RSI'] = processor.processed_data[ticker]['RSI_14']
                price_data[f'{ticker}_Volume'] = processor.processed_data[ticker]['Volume']
        
        # Create correlation matrices
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(18, 14))
        
        # 1. Price Correlations
        price_cols = [col for col in price_data.columns if 'Close' in col]
        price_corr = price_data[price_cols].corr()
        
        sns.heatmap(price_corr, annot=True, cmap='coolwarm', center=0, 
                   ax=ax1, square=True, linewidths=0.5)
        ax1.set_title('Stock Price Correlations', fontweight='bold')
        
        # 2. RSI Correlations
        rsi_cols = [col for col in price_data.columns if 'RSI' in col]
        rsi_corr = price_data[rsi_cols].corr()
        
        sns.heatmap(rsi_corr, annot=True, cmap='coolwarm', center=0,
                   ax=ax2, square=True, linewidths=0.5)
        ax2.set_title('RSI Correlations', fontweight='bold')
        
        # 3. Volume Correlations
        vol_cols = [col for col in price_data.columns if 'Volume' in col]
        vol_corr = price_data[vol_cols].corr()
        
        sns.heatmap(vol_corr, annot=True, cmap='coolwarm', center=0,
                   ax=ax3, square=True, linewidths=0.5)
        ax3.set_title('Volume Correlations', fontweight='bold')
        
        # 4. Cross-Asset Analysis (Price vs RSI)
        cross_data = pd.DataFrame()
        for ticker in tickers:
            if ticker in processor.processed_data:
                cross_data[f'{ticker}_Price_Change'] = processor.processed_data[ticker]['Price_Change_1d']
                cross_data[f'{ticker}_RSI'] = processor.processed_data[ticker]['RSI_14']
        
        # Calculate correlation between price changes and RSI
        cross_corr = cross_data.corr()
        
        sns.heatmap(cross_corr, annot=True, cmap='RdBu_r', center=0,
                   ax=ax4, square=True, linewidths=0.5)
        ax4.set_title('Price Change vs RSI Cross-Correlations', fontweight='bold')
        
        plt.suptitle('Market Correlation Analysis', fontsize=18, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0.02, 1, 0.95])
        plt.subplots_adjust(hspace=0.3, wspace=0.25)
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.show()
        print(f"✅ Correlation analysis saved as {save_path}")
        
    def create_performance_comparison(self, save_path="performance_comparison.png"):
        """Create performance comparison charts"""
        print("📈 Creating performance comparison...")
        
        # Get data for all tickers (expanded list)
        tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", "NFLX", "AMD", "CRM"]
        processor = StockDataProcessor(tickers, period="1y")
        processor.download_data()
        processor.process_all_data()
        
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(18, 14))
        
        # 1. Normalized Price Performance
        normalized_prices = pd.DataFrame()
        for ticker in tickers:
            if ticker in processor.processed_data:
                prices = processor.processed_data[ticker]['Close']
                normalized_prices[ticker] = (prices / prices.iloc[0] - 1) * 100
        
        for ticker in normalized_prices.columns:
            ax1.plot(normalized_prices.index, normalized_prices[ticker], 
                    label=ticker, linewidth=2, alpha=0.8)
        
        ax1.set_title('Normalized Price Performance (% Change)', fontweight='bold')
        ax1.set_ylabel('Performance (%)')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        ax1.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        # 2. Volatility Comparison
        volatilities = {}
        for ticker in tickers:
            if ticker in processor.processed_data:
                vol = processor.processed_data[ticker]['Volatility_20'].iloc[-1]
                volatilities[ticker] = vol
        
        bars = ax2.bar(volatilities.keys(), volatilities.values(), 
                      color=['red' if v > np.mean(list(volatilities.values())) else 'green' 
                            for v in volatilities.values()])
        ax2.set_title('Current 20-Day Volatility Comparison', fontweight='bold')
        ax2.set_ylabel('Volatility')
        plt.setp(ax2.get_xticklabels(), rotation=45, ha='right')
        
        # Add value labels on bars
        for bar, (ticker, vol) in zip(bars, volatilities.items()):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{vol:.2f}', ha='center', va='bottom', fontweight='bold')
        
        # 3. RSI Distribution
        rsi_data = []
        rsi_labels = []
        for ticker in tickers:
            if ticker in processor.processed_data:
                rsi_data.append(processor.processed_data[ticker]['RSI_14'].dropna())
                rsi_labels.append(ticker)
        
        ax3.boxplot(rsi_data, labels=rsi_labels)
        ax3.axhline(y=70, color='red', linestyle='--', alpha=0.7, label='Overbought')
        ax3.axhline(y=30, color='green', linestyle='--', alpha=0.7, label='Oversold')
        ax3.axhline(y=50, color='gray', linestyle='-', alpha=0.5, label='Neutral')
        ax3.set_title('RSI Distribution Comparison', fontweight='bold')
        ax3.set_ylabel('RSI Value')
        ax3.legend()
        ax3.grid(True, alpha=0.3)
        
        # 4. Volume Profile
        avg_volumes = {}
        for ticker in tickers:
            if ticker in processor.processed_data:
                vol = processor.processed_data[ticker]['Volume'].mean()
                avg_volumes[ticker] = vol / 1e6  # Convert to millions
        
        bars = ax4.bar(avg_volumes.keys(), avg_volumes.values(), 
                      color=plt.cm.viridis(np.linspace(0, 1, len(avg_volumes))))
        ax4.set_title('Average Daily Volume Comparison', fontweight='bold')
        ax4.set_ylabel('Volume (Millions)')
        plt.setp(ax4.get_xticklabels(), rotation=45, ha='right')
        
        # Add value labels on bars
        for bar, (ticker, vol) in zip(bars, avg_volumes.items()):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height,
                    f'{vol:.1f}M', ha='center', va='bottom', fontweight='bold')
        
        plt.suptitle('Multi-Stock Performance Comparison', fontsize=18, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0.02, 1, 0.95])
        plt.subplots_adjust(hspace=0.3, wspace=0.25)
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.show()
        print(f"✅ Performance comparison saved as {save_path}")
        
    def create_all_visualizations(self):
        """Create all visualization types"""
        print("🎨 Creating comprehensive visualization suite...")
        print("=" * 60)
        
        # Create all visualizations
        self.create_technical_analysis_dashboard("AAPL", "dashboard_AAPL.png")
        self.create_technical_analysis_dashboard("TSLA", "dashboard_TSLA.png")
        self.create_prediction_heatmap("prediction_heatmap.png")
        self.create_correlation_analysis("correlation_analysis.png")
        self.create_performance_comparison("performance_comparison.png")
        
        print("\n🎉 All visualizations created successfully!")
        print("📁 Generated files:")
        print("  • dashboard_AAPL.png - Technical analysis for Apple")
        print("  • dashboard_TSLA.png - Technical analysis for Tesla")
        print("  • prediction_heatmap.png - Current AI predictions")
        print("  • correlation_analysis.png - Market correlations")
        print("  • performance_comparison.png - Multi-stock comparison")

def main():
    """Main function to create visualizations"""
    visualizer = TradingVisualizer()
    
    print("🎨 AI Trading Agent - Visualization Suite")
    print("=" * 50)
    print("Choose visualization type:")
    print("1. Technical Analysis Dashboard (AAPL)")
    print("2. Technical Analysis Dashboard (TSLA)")
    print("3. Prediction Heatmap")
    print("4. Correlation Analysis")
    print("5. Performance Comparison")
    print("6. Create All Visualizations")
    
    try:
        choice = input("\nEnter your choice (1-6): ").strip()
        
        if choice == "1":
            visualizer.create_technical_analysis_dashboard("AAPL")
        elif choice == "2":
            visualizer.create_technical_analysis_dashboard("TSLA")
        elif choice == "3":
            visualizer.create_prediction_heatmap()
        elif choice == "4":
            visualizer.create_correlation_analysis()
        elif choice == "5":
            visualizer.create_performance_comparison()
        elif choice == "6":
            visualizer.create_all_visualizations()
        else:
            print("Invalid choice. Creating all visualizations...")
            visualizer.create_all_visualizations()
            
    except KeyboardInterrupt:
        print("\n⏹️ Visualization interrupted by user")
    except Exception as e:
        print(f"\n❌ Error creating visualizations: {e}")

if __name__ == "__main__":
    main()
