#!/usr/bin/env python3
"""
Enhanced visualization suite with expanded stock coverage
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

class EnhancedTradingVisualizer:
    """Enhanced visualizations with more stocks and sector analysis"""
    
    def __init__(self):
        self.agent = StockTradingAgent()
        self.agent.load_model()
        self.agent.setup_environment()
        
        # Expanded stock list with sectors
        self.stock_sectors = {
            # Big Tech
            "AAPL": "Big Tech", "MSFT": "Big Tech", "GOOGL": "Big Tech", "AMZN": "Big Tech",
            "META": "Big Tech", "NFLX": "Big Tech",
            
            # Semiconductors
            "NVDA": "Semiconductors", "AMD": "Semiconductors", "INTC": "Semiconductors",
            
            # Electric Vehicles & Clean Energy
            "TSLA": "EV & Clean Energy", 
            
            # Enterprise Software
            "CRM": "Enterprise Software", "ORCL": "Enterprise Software", "ADBE": "Enterprise Software",
            "SNOW": "Enterprise Software", "PLTR": "Enterprise Software", "MDB": "Enterprise Software",
            "DDOG": "Enterprise Software",
            
            # Fintech & Payments
            "PYPL": "Fintech", "SQ": "Fintech", "COIN": "Fintech",
            
            # Transportation & Mobility
            "UBER": "Transportation",
            
            # E-commerce & Retail
            "SHOP": "E-commerce",
            
            # Communication & Collaboration
            "ZM": "Communication", "TWLO": "Communication",
            
            # Streaming & Media
            "ROKU": "Streaming"
        }
        
        self.all_tickers = list(self.stock_sectors.keys())
        
    def create_sector_analysis(self, save_path="sector_analysis.png"):
        """Create comprehensive sector-based analysis"""
        print("🏢 Creating sector analysis...")
        
        # Get predictions for all stocks
        print("🔮 Getting predictions for all stocks...")
        predictions = {}
        
        # Process in batches to avoid overwhelming the API
        batch_size = 5
        for i in range(0, len(self.all_tickers), batch_size):
            batch = self.all_tickers[i:i+batch_size]
            print(f"  Processing batch {i//batch_size + 1}: {batch}")
            
            for ticker in batch:
                try:
                    prediction = self.agent.run_live_prediction(ticker)
                    if prediction:
                        predictions[ticker] = prediction
                        print(f"    ✅ {ticker}: {prediction['action_type']} ({prediction['position_size']:.1%})")
                    else:
                        print(f"    ❌ {ticker}: No prediction")
                except Exception as e:
                    print(f"    ❌ {ticker}: Error - {e}")
        
        if not predictions:
            print("❌ No predictions available")
            return
            
        # Organize by sectors
        sector_data = {}
        for ticker, pred in predictions.items():
            sector = self.stock_sectors.get(ticker, "Other")
            if sector not in sector_data:
                sector_data[sector] = []
            sector_data[sector].append({
                'ticker': ticker,
                'action': pred['action_type'],
                'position_size': pred['position_size'],
                'price': pred['current_price']
            })
        
        # Create comprehensive visualization
        fig = plt.figure(figsize=(20, 16))
        
        # 1. Sector Action Distribution
        ax1 = plt.subplot(2, 3, 1)
        sector_actions = {}
        for sector, stocks in sector_data.items():
            actions = [s['action'] for s in stocks]
            sector_actions[sector] = {
                'BUY': actions.count('BUY'),
                'HOLD': actions.count('HOLD'), 
                'SELL': actions.count('SELL')
            }
        
        # Create stacked bar chart
        sectors = list(sector_actions.keys())
        buy_counts = [sector_actions[s]['BUY'] for s in sectors]
        hold_counts = [sector_actions[s]['HOLD'] for s in sectors]
        sell_counts = [sector_actions[s]['SELL'] for s in sectors]
        
        x = np.arange(len(sectors))
        width = 0.6
        
        ax1.bar(x, buy_counts, width, label='BUY', color='green', alpha=0.8)
        ax1.bar(x, hold_counts, width, bottom=buy_counts, label='HOLD', color='gray', alpha=0.8)
        ax1.bar(x, sell_counts, width, bottom=np.array(buy_counts) + np.array(hold_counts), 
                label='SELL', color='red', alpha=0.8)
        
        ax1.set_title('Actions by Sector', fontweight='bold', fontsize=14)
        ax1.set_xticks(x)
        ax1.set_xticklabels(sectors, rotation=45, ha='right')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # 2. Average Position Size by Sector
        ax2 = plt.subplot(2, 3, 2)
        sector_avg_position = {}
        for sector, stocks in sector_data.items():
            avg_pos = np.mean([s['position_size'] for s in stocks])
            sector_avg_position[sector] = avg_pos
        
        bars = ax2.bar(sector_avg_position.keys(), 
                      [v * 100 for v in sector_avg_position.values()],
                      color=plt.cm.viridis(np.linspace(0, 1, len(sector_avg_position))))
        ax2.set_title('Average Position Size by Sector', fontweight='bold', fontsize=14)
        ax2.set_ylabel('Position Size (%)')
        plt.setp(ax2.get_xticklabels(), rotation=45, ha='right')
        ax2.grid(True, alpha=0.3)
        
        # Add value labels on bars
        for bar, (sector, avg_pos) in zip(bars, sector_avg_position.items()):
            height = bar.get_height()
            ax2.text(bar.get_x() + bar.get_width()/2., height,
                    f'{avg_pos:.1%}', ha='center', va='bottom', fontweight='bold')
        
        # 3. Price Distribution by Sector
        ax3 = plt.subplot(2, 3, 3)
        sector_prices = []
        sector_labels = []
        for sector, stocks in sector_data.items():
            prices = [s['price'] for s in stocks]
            sector_prices.extend(prices)
            sector_labels.extend([sector] * len(prices))
        
        # Create box plot
        price_df = pd.DataFrame({'Sector': sector_labels, 'Price': sector_prices})
        sns.boxplot(data=price_df, x='Sector', y='Price', ax=ax3)
        ax3.set_title('Price Distribution by Sector', fontweight='bold', fontsize=14)
        plt.setp(ax3.get_xticklabels(), rotation=45, ha='right')
        ax3.grid(True, alpha=0.3)
        
        # 4. Individual Stock Heatmap
        ax4 = plt.subplot(2, 3, (4, 6))  # Span 3 columns
        
        # Prepare heatmap data
        tickers = list(predictions.keys())
        action_map = {'HOLD': 0, 'BUY': 1, 'SELL': -1}
        
        # Create matrix: rows = metrics, cols = stocks
        heatmap_data = []
        row_labels = []
        
        # Action row
        actions = [action_map[predictions[t]['action_type']] for t in tickers]
        heatmap_data.append(actions)
        row_labels.append('Action')
        
        # Position size row (normalized)
        positions = [predictions[t]['position_size'] for t in tickers]
        heatmap_data.append(positions)
        row_labels.append('Position Size')
        
        # Price row (normalized by max price)
        prices = [predictions[t]['current_price'] for t in tickers]
        max_price = max(prices)
        normalized_prices = [p / max_price for p in prices]
        heatmap_data.append(normalized_prices)
        row_labels.append('Price (Normalized)')
        
        heatmap_data = np.array(heatmap_data)
        
        # Create heatmap
        im = ax4.imshow(heatmap_data, cmap='RdYlGn', aspect='auto', vmin=-1, vmax=1)
        
        # Set ticks and labels
        ax4.set_xticks(range(len(tickers)))
        ax4.set_xticklabels(tickers, rotation=45, ha='right')
        ax4.set_yticks(range(len(row_labels)))
        ax4.set_yticklabels(row_labels)
        ax4.set_title('Stock Analysis Heatmap', fontweight='bold', fontsize=14)
        
        # Add text annotations
        for i in range(len(row_labels)):
            for j in range(len(tickers)):
                if i == 0:  # Action row
                    action = predictions[tickers[j]]['action_type']
                    text = action
                elif i == 1:  # Position size row
                    text = f"{predictions[tickers[j]]['position_size']:.0%}"
                else:  # Price row
                    text = f"${predictions[tickers[j]]['current_price']:.0f}"
                
                # Choose text color based on background
                color = 'white' if abs(heatmap_data[i, j]) > 0.5 else 'black'
                ax4.text(j, i, text, ha='center', va='center', 
                        color=color, fontweight='bold', fontsize=8)
        
        plt.colorbar(im, ax=ax4, label='Normalized Value', shrink=0.8)
        
        plt.suptitle('AI Trading Agent - Comprehensive Sector Analysis', 
                    fontsize=20, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0.02, 1, 0.95])
        plt.subplots_adjust(hspace=0.4, wspace=0.3)
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.show()
        print(f"✅ Sector analysis saved as {save_path}")
        
        # Print summary
        print(f"\n📊 Sector Analysis Summary:")
        print(f"  Total stocks analyzed: {len(predictions)}")
        print(f"  Sectors covered: {len(sector_data)}")
        for sector, stocks in sector_data.items():
            actions = [s['action'] for s in stocks]
            print(f"  {sector}: {len(stocks)} stocks - "
                  f"BUY: {actions.count('BUY')}, "
                  f"HOLD: {actions.count('HOLD')}, "
                  f"SELL: {actions.count('SELL')}")
    
    def create_mega_correlation_matrix(self, save_path="mega_correlation.png"):
        """Create a large correlation matrix with many stocks"""
        print("🔗 Creating mega correlation matrix...")
        
        # Use a subset for correlation (too many stocks would be unreadable)
        top_tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", 
                      "NFLX", "AMD", "CRM", "ORCL", "ADBE", "PYPL", "UBER"]
        
        processor = StockDataProcessor(top_tickers, period="1y")
        processor.download_data()
        processor.process_all_data()
        
        # Combine price data
        price_data = pd.DataFrame()
        for ticker in top_tickers:
            if ticker in processor.processed_data:
                price_data[ticker] = processor.processed_data[ticker]['Close']
        
        # Calculate correlation
        correlation_matrix = price_data.corr()
        
        # Create visualization
        fig, ax = plt.subplots(figsize=(16, 14))
        
        # Create heatmap with better styling
        mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))  # Hide upper triangle
        sns.heatmap(correlation_matrix, mask=mask, annot=True, cmap='coolwarm', 
                   center=0, square=True, linewidths=0.5, cbar_kws={"shrink": .8},
                   fmt='.2f', ax=ax)
        
        ax.set_title('Stock Price Correlation Matrix (Top 14 Tech Stocks)', 
                    fontweight='bold', fontsize=16, pad=20)
        
        plt.tight_layout()
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.show()
        print(f"✅ Mega correlation matrix saved as {save_path}")
    
    def create_performance_leaderboard(self, save_path="performance_leaderboard.png"):
        """Create a performance leaderboard with rankings"""
        print("🏆 Creating performance leaderboard...")
        
        # Get data for performance calculation
        top_tickers = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META", 
                      "NFLX", "AMD", "CRM", "ORCL", "ADBE", "PYPL", "UBER", "SHOP"]
        
        processor = StockDataProcessor(top_tickers, period="1y")
        processor.download_data()
        processor.process_all_data()
        
        # Calculate performance metrics
        performance_data = []
        for ticker in top_tickers:
            if ticker in processor.processed_data:
                data = processor.processed_data[ticker]
                if len(data) > 1:
                    # Calculate metrics
                    total_return = (data['Close'].iloc[-1] / data['Close'].iloc[0] - 1) * 100
                    volatility = data['Price_Change_1d'].std() * np.sqrt(252) * 100  # Annualized
                    current_rsi = data['RSI_14'].iloc[-1]
                    avg_volume = data['Volume'].mean() / 1e6  # In millions
                    current_price = data['Close'].iloc[-1]
                    
                    performance_data.append({
                        'Ticker': ticker,
                        'Total Return (%)': total_return,
                        'Volatility (%)': volatility,
                        'Current RSI': current_rsi,
                        'Avg Volume (M)': avg_volume,
                        'Current Price': current_price,
                        'Sector': self.stock_sectors.get(ticker, 'Other')
                    })
        
        df = pd.DataFrame(performance_data)
        df = df.sort_values('Total Return (%)', ascending=False)
        
        # Create visualization
        fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(20, 16))
        
        # 1. Return Ranking
        colors = ['green' if x > 0 else 'red' for x in df['Total Return (%)']]
        bars1 = ax1.barh(df['Ticker'], df['Total Return (%)'], color=colors, alpha=0.7)
        ax1.set_title('1-Year Total Return Ranking', fontweight='bold', fontsize=14)
        ax1.set_xlabel('Return (%)')
        ax1.axvline(x=0, color='black', linestyle='-', alpha=0.3)
        ax1.grid(True, alpha=0.3)
        
        # Add value labels
        for bar, value in zip(bars1, df['Total Return (%)']):
            width = bar.get_width()
            ax1.text(width + (1 if width > 0 else -1), bar.get_y() + bar.get_height()/2,
                    f'{value:.1f}%', ha='left' if width > 0 else 'right', 
                    va='center', fontweight='bold', fontsize=10)
        
        # 2. Risk vs Return Scatter
        scatter = ax2.scatter(df['Volatility (%)'], df['Total Return (%)'], 
                            c=df['Current RSI'], cmap='RdYlGn_r', s=100, alpha=0.7)
        ax2.set_xlabel('Volatility (%)')
        ax2.set_ylabel('Total Return (%)')
        ax2.set_title('Risk vs Return (Color = RSI)', fontweight='bold', fontsize=14)
        ax2.grid(True, alpha=0.3)
        ax2.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        ax2.axvline(x=df['Volatility (%)'].median(), color='gray', linestyle='--', alpha=0.5, label='Median Vol')
        
        # Add stock labels
        for i, row in df.iterrows():
            ax2.annotate(row['Ticker'], (row['Volatility (%)'], row['Total Return (%)']),
                        xytext=(5, 5), textcoords='offset points', fontsize=9, alpha=0.8)
        
        plt.colorbar(scatter, ax=ax2, label='Current RSI')
        ax2.legend()
        
        # 3. Volume vs Price
        scatter2 = ax3.scatter(df['Avg Volume (M)'], df['Current Price'], 
                             c=df['Total Return (%)'], cmap='RdYlGn', s=100, alpha=0.7)
        ax3.set_xlabel('Average Volume (Millions)')
        ax3.set_ylabel('Current Price ($)')
        ax3.set_title('Volume vs Price (Color = Return)', fontweight='bold', fontsize=14)
        ax3.grid(True, alpha=0.3)
        ax3.set_xscale('log')
        ax3.set_yscale('log')
        
        # Add stock labels
        for i, row in df.iterrows():
            ax3.annotate(row['Ticker'], (row['Avg Volume (M)'], row['Current Price']),
                        xytext=(5, 5), textcoords='offset points', fontsize=9, alpha=0.8)
        
        plt.colorbar(scatter2, ax=ax3, label='Total Return (%)')
        
        # 4. Sector Performance
        sector_performance = df.groupby('Sector')['Total Return (%)'].mean().sort_values(ascending=False)
        bars4 = ax4.bar(range(len(sector_performance)), sector_performance.values,
                       color=plt.cm.viridis(np.linspace(0, 1, len(sector_performance))))
        ax4.set_title('Average Return by Sector', fontweight='bold', fontsize=14)
        ax4.set_ylabel('Average Return (%)')
        ax4.set_xticks(range(len(sector_performance)))
        ax4.set_xticklabels(sector_performance.index, rotation=45, ha='right')
        ax4.grid(True, alpha=0.3)
        ax4.axhline(y=0, color='black', linestyle='-', alpha=0.3)
        
        # Add value labels
        for bar, value in zip(bars4, sector_performance.values):
            height = bar.get_height()
            ax4.text(bar.get_x() + bar.get_width()/2., height + (1 if height > 0 else -3),
                    f'{value:.1f}%', ha='center', va='bottom' if height > 0 else 'top', 
                    fontweight='bold', fontsize=10)
        
        plt.suptitle('Stock Performance Leaderboard & Analysis', 
                    fontsize=20, fontweight='bold', y=0.98)
        plt.tight_layout(rect=[0, 0.02, 1, 0.95])
        plt.subplots_adjust(hspace=0.3, wspace=0.25)
        plt.savefig(save_path, dpi=300, bbox_inches='tight', facecolor='white')
        plt.show()
        print(f"✅ Performance leaderboard saved as {save_path}")
        
        # Print top performers
        print(f"\n🏆 Top 5 Performers (1-Year Return):")
        for i, row in df.head().iterrows():
            print(f"  {i+1}. {row['Ticker']} ({row['Sector']}): {row['Total Return (%)']:+.1f}%")

def main():
    """Main function for enhanced visualizations"""
    visualizer = EnhancedTradingVisualizer()
    
    print("🎨 Enhanced AI Trading Agent - Visualization Suite")
    print("=" * 60)
    print("Choose visualization type:")
    print("1. Comprehensive Sector Analysis (25 stocks)")
    print("2. Mega Correlation Matrix (14 top stocks)")
    print("3. Performance Leaderboard (15 stocks)")
    print("4. Create All Enhanced Visualizations")
    
    try:
        choice = input("\nEnter your choice (1-4): ").strip()
        
        if choice == "1":
            visualizer.create_sector_analysis()
        elif choice == "2":
            visualizer.create_mega_correlation_matrix()
        elif choice == "3":
            visualizer.create_performance_leaderboard()
        elif choice == "4":
            print("🎨 Creating all enhanced visualizations...")
            visualizer.create_sector_analysis()
            visualizer.create_mega_correlation_matrix()
            visualizer.create_performance_leaderboard()
            print("\n🎉 All enhanced visualizations completed!")
        else:
            print("Invalid choice. Creating sector analysis...")
            visualizer.create_sector_analysis()
            
    except KeyboardInterrupt:
        print("\n⏹️ Visualization interrupted by user")
    except Exception as e:
        print(f"\n❌ Error creating visualizations: {e}")

if __name__ == "__main__":
    main()
