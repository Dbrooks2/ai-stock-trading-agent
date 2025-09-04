#!/usr/bin/env python3
"""
Broker Integration Templates for Live Trading
Supports multiple popular brokers with paper trading capabilities
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Tuple
import requests
import json
from datetime import datetime

class BrokerInterface(ABC):
    """Abstract base class for broker integrations"""
    
    @abstractmethod
    def authenticate(self, credentials: Dict) -> bool:
        """Authenticate with broker API"""
        pass
    
    @abstractmethod
    def get_account_info(self) -> Dict:
        """Get account information"""
        pass
    
    @abstractmethod
    def get_positions(self) -> List[Dict]:
        """Get current positions"""
        pass
    
    @abstractmethod
    def get_real_time_price(self, ticker: str) -> Optional[float]:
        """Get real-time price for ticker"""
        pass
    
    @abstractmethod
    def place_order(self, ticker: str, side: str, quantity: int, order_type: str = "market") -> Dict:
        """Place an order"""
        pass
    
    @abstractmethod
    def cancel_order(self, order_id: str) -> bool:
        """Cancel an order"""
        pass

class AlpacaBroker(BrokerInterface):
    """
    Alpaca Markets integration
    Popular choice for algorithmic trading with free paper trading
    """
    
    def __init__(self, paper_trading: bool = True):
        self.paper_trading = paper_trading
        self.base_url = "https://paper-api.alpaca.markets" if paper_trading else "https://api.alpaca.markets"
        self.headers = {}
        self.authenticated = False
    
    def authenticate(self, credentials: Dict) -> bool:
        """
        Authenticate with Alpaca API
        credentials should contain: {'api_key': 'your_key', 'secret_key': 'your_secret'}
        """
        try:
            self.headers = {
                'APCA-API-KEY-ID': credentials['api_key'],
                'APCA-API-SECRET-KEY': credentials['secret_key']
            }
            
            # Test authentication
            response = requests.get(f"{self.base_url}/v2/account", headers=self.headers)
            if response.status_code == 200:
                self.authenticated = True
                print("✅ Alpaca authentication successful")
                return True
            else:
                print(f"❌ Alpaca authentication failed: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"❌ Alpaca authentication error: {e}")
            return False
    
    def get_account_info(self) -> Dict:
        """Get Alpaca account information"""
        if not self.authenticated:
            return {}
        
        try:
            response = requests.get(f"{self.base_url}/v2/account", headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Error getting account info: {response.status_code}")
                return {}
        except Exception as e:
            print(f"❌ Account info error: {e}")
            return {}
    
    def get_positions(self) -> List[Dict]:
        """Get current positions from Alpaca"""
        if not self.authenticated:
            return []
        
        try:
            response = requests.get(f"{self.base_url}/v2/positions", headers=self.headers)
            if response.status_code == 200:
                return response.json()
            else:
                print(f"❌ Error getting positions: {response.status_code}")
                return []
        except Exception as e:
            print(f"❌ Positions error: {e}")
            return []
    
    def get_real_time_price(self, ticker: str) -> Optional[float]:
        """Get real-time price from Alpaca"""
        if not self.authenticated:
            return None
        
        try:
            response = requests.get(
                f"{self.base_url}/v2/stocks/{ticker}/quotes/latest",
                headers=self.headers
            )
            if response.status_code == 200:
                data = response.json()
                return (data['quote']['ask_price'] + data['quote']['bid_price']) / 2
            else:
                return None
        except Exception as e:
            print(f"❌ Price error for {ticker}: {e}")
            return None
    
    def place_order(self, ticker: str, side: str, quantity: int, order_type: str = "market") -> Dict:
        """Place order with Alpaca"""
        if not self.authenticated:
            return {"error": "Not authenticated"}
        
        order_data = {
            "symbol": ticker,
            "qty": quantity,
            "side": side.lower(),  # "buy" or "sell"
            "type": order_type,
            "time_in_force": "day"
        }
        
        try:
            response = requests.post(
                f"{self.base_url}/v2/orders",
                headers=self.headers,
                json=order_data
            )
            
            if response.status_code == 201:
                return response.json()
            else:
                return {"error": f"Order failed: {response.status_code}"}
                
        except Exception as e:
            return {"error": f"Order error: {e}"}
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel order with Alpaca"""
        if not self.authenticated:
            return False
        
        try:
            response = requests.delete(
                f"{self.base_url}/v2/orders/{order_id}",
                headers=self.headers
            )
            return response.status_code == 204
        except Exception as e:
            print(f"❌ Cancel order error: {e}")
            return False

class InteractiveBrokersBroker(BrokerInterface):
    """
    Interactive Brokers integration template
    Note: IB requires their TWS or IB Gateway software running
    """
    
    def __init__(self, paper_trading: bool = True):
        self.paper_trading = paper_trading
        self.base_url = "https://localhost:5000/v1/api"  # IB Gateway default
        self.authenticated = False
        
        print("📋 Interactive Brokers Setup Required:")
        print("   1. Install IB Gateway or TWS")
        print("   2. Enable API access")
        print("   3. Configure paper trading account")
        print("   4. Start IB Gateway with API enabled")
    
    def authenticate(self, credentials: Dict) -> bool:
        """IB uses session-based authentication"""
        # IB authentication is more complex - requires session management
        print("🔧 IB authentication requires TWS/Gateway setup")
        return False
    
    def get_account_info(self) -> Dict:
        """Get IB account info"""
        return {"status": "IB integration template - implement based on your needs"}
    
    def get_positions(self) -> List[Dict]:
        """Get IB positions"""
        return []
    
    def get_real_time_price(self, ticker: str) -> Optional[float]:
        """Get real-time price from IB"""
        return None
    
    def place_order(self, ticker: str, side: str, quantity: int, order_type: str = "market") -> Dict:
        """Place order with IB"""
        return {"status": "IB order template - implement based on your needs"}
    
    def cancel_order(self, order_id: str) -> bool:
        """Cancel IB order"""
        return False

class TDAmeritradeBroker(BrokerInterface):
    """
    TD Ameritrade integration template
    Note: TD Ameritrade was acquired by Charles Schwab
    """
    
    def __init__(self, paper_trading: bool = True):
        self.paper_trading = paper_trading
        self.base_url = "https://api.tdameritrade.com/v1"
        self.authenticated = False
        
        print("📋 TD Ameritrade Notes:")
        print("   • TD Ameritrade was acquired by Charles Schwab")
        print("   • API access may be limited for new users")
        print("   • Consider Schwab API for new integrations")
    
    def authenticate(self, credentials: Dict) -> bool:
        """TD Ameritrade OAuth authentication"""
        print("🔧 TD Ameritrade requires OAuth setup")
        return False
    
    def get_account_info(self) -> Dict:
        return {"status": "TDA integration template"}
    
    def get_positions(self) -> List[Dict]:
        return []
    
    def get_real_time_price(self, ticker: str) -> Optional[float]:
        return None
    
    def place_order(self, ticker: str, side: str, quantity: int, order_type: str = "market") -> Dict:
        return {"status": "TDA order template"}
    
    def cancel_order(self, order_id: str) -> bool:
        return False

class BrokerFactory:
    """Factory to create broker instances"""
    
    @staticmethod
    def create_broker(broker_name: str, paper_trading: bool = True) -> BrokerInterface:
        """Create broker instance"""
        
        brokers = {
            "alpaca": AlpacaBroker,
            "ib": InteractiveBrokersBroker,
            "tda": TDAmeritradeBroker
        }
        
        if broker_name.lower() not in brokers:
            raise ValueError(f"Unsupported broker: {broker_name}")
        
        return brokers[broker_name.lower()](paper_trading)
    
    @staticmethod
    def list_supported_brokers() -> List[str]:
        """List supported brokers"""
        return ["alpaca", "ib", "tda"]

def setup_broker_credentials():
    """Interactive setup for broker credentials"""
    
    print("🔐 Broker Credentials Setup")
    print("=" * 40)
    
    print("\n📋 Supported Brokers:")
    for i, broker in enumerate(BrokerFactory.list_supported_brokers(), 1):
        print(f"  {i}. {broker.upper()}")
    
    choice = input("\nChoose broker (1-3): ").strip()
    
    if choice == "1":  # Alpaca
        print("\n🦙 Alpaca Setup:")
        print("1. Go to https://alpaca.markets")
        print("2. Create account (paper trading is free)")
        print("3. Generate API keys in dashboard")
        print("4. Enter credentials below:")
        
        api_key = input("API Key: ").strip()
        secret_key = input("Secret Key: ").strip()
        
        credentials = {
            "broker": "alpaca",
            "api_key": api_key,
            "secret_key": secret_key
        }
        
        # Save credentials (in production, encrypt this!)
        with open("broker_credentials.json", "w") as f:
            json.dump(credentials, f, indent=2)
        
        print("✅ Credentials saved to broker_credentials.json")
        print("⚠️ Keep this file secure!")
        
        return credentials
    
    else:
        print("🔧 Other brokers require additional setup")
        print("Please refer to their documentation")
        return {}

def test_broker_connection():
    """Test broker connection"""
    
    try:
        with open("broker_credentials.json", "r") as f:
            credentials = json.load(f)
    except FileNotFoundError:
        print("❌ No credentials file found. Run setup first.")
        return
    
    broker_name = credentials.get("broker", "alpaca")
    
    try:
        broker = BrokerFactory.create_broker(broker_name, paper_trading=True)
        
        if broker.authenticate(credentials):
            print("✅ Broker connection successful!")
            
            # Test account info
            account = broker.get_account_info()
            if account:
                print(f"💰 Account Status: {account.get('status', 'Unknown')}")
                print(f"💵 Buying Power: ${account.get('buying_power', 0)}")
            
            # Test positions
            positions = broker.get_positions()
            print(f"📊 Current Positions: {len(positions)}")
            
        else:
            print("❌ Broker authentication failed")
            
    except Exception as e:
        print(f"❌ Broker test error: {e}")

if __name__ == "__main__":
    print("🏦 Broker Integration Setup")
    print("=" * 30)
    print("1. Setup Credentials")
    print("2. Test Connection")
    
    choice = input("Choose option (1-2): ").strip()
    
    if choice == "1":
        setup_broker_credentials()
    elif choice == "2":
        test_broker_connection()
    else:
        print("❌ Invalid choice")
