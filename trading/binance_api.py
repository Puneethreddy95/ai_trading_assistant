import requests
import pandas as pd

# Public API endpoints for Binance
BINANCE_API_URL = "https://api.binance.com/api/v3"

def get_current_prices():
    """Fetches top 6 prices by 24h volume dynamically."""
    try:
        url = f"{BINANCE_API_URL}/ticker/24hr"
        response = requests.get(url)
        data = response.json()
        
        if isinstance(data, dict) and 'code' in data:
            return {}
            
        # Filter for USDT pairs and sort by quoteVolume
        usdt_pairs = [item for item in data if item.get("symbol", "").endswith("USDT")]
        sorted_pairs = sorted(usdt_pairs, key=lambda x: float(x["quoteVolume"]), reverse=True)
        
        # Take top 6
        top_6 = sorted_pairs[:6]
        prices = {}
        for item in top_6:
            prices[item["symbol"]] = round(float(item["lastPrice"]), 2)
        return prices
    except Exception as e:
        print(f"Error fetching prices: {e}")
        return {}

def get_historical_dataframe(symbol, interval='1h', limit=100):
    """Fetches historical kline data and returns a Pandas DataFrame."""
    try:
        url = f"{BINANCE_API_URL}/klines"
        params = {
            'symbol': symbol,
            'interval': interval,
            'limit': limit
        }
        response = requests.get(url, params=params)
        data = response.json()
        
        if not data or (isinstance(data, dict) and 'code' in data): # error handling
            return pd.DataFrame()
            
        df = pd.DataFrame(data, columns=[
            'timestamp', 'open', 'high', 'low', 'close', 'volume', 
            'close_time', 'quote_asset_volume', 'number_of_trades', 
            'taker_buy_base_asset_volume', 'taker_buy_quote_asset_volume', 'ignore'
        ])
        
        # Format dataframe
        df['timestamp'] = pd.to_datetime(df['timestamp'], unit='ms')
        numeric_cols = ['open', 'high', 'low', 'close', 'volume']
        df[numeric_cols] = df[numeric_cols].apply(pd.to_numeric, axis=1)
        
        df.set_index('timestamp', inplace=True)
        return df[['open', 'high', 'low', 'close', 'volume']]
    except Exception as e:
        print(f"Error fetching market data for {symbol}: {e}")
        return pd.DataFrame()

def get_market_depth(symbol):
    """Fetches order book to estimate buy/sell pressure."""
    try:
        url = f"{BINANCE_API_URL}/depth"
        params = {'symbol': symbol, 'limit': 100}
        response = requests.get(url, params=params)
        data = response.json()
        
        if 'code' in data:
            return {"buyers": 50, "sellers": 50}
            
        bids = sum(float(b[1]) for b in data.get('bids', [])) # Buyers
        asks = sum(float(a[1]) for a in data.get('asks', [])) # Sellers
        
        total = bids + asks
        if total == 0:
            return {"buyers": 50, "sellers": 50}
            
        buyer_pct = round((bids / total) * 100)
        return {"buyers": buyer_pct, "sellers": 100 - buyer_pct}
    except Exception as e:
        return {"buyers": 50, "sellers": 50}

def execute_trade(symbol, side, quantity):
    # To be implemented when API keys are added
    pass
