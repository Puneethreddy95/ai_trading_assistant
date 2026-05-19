import pandas as pd

def calculate_rsi(df, period=14):
    """Calculates Relative Strength Index (RSI)."""
    if df.empty or len(df) < period:
        return None
        
    delta = df['close'].diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

def calculate_macd(df, short_window=12, long_window=26, signal_window=9):
    """Calculates MACD and Signal Line."""
    if df.empty or len(df) < long_window:
        return None, None
        
    short_ema = df['close'].ewm(span=short_window, adjust=False).mean()
    long_ema = df['close'].ewm(span=long_window, adjust=False).mean()
    
    macd = short_ema - long_ema
    signal_line = macd.ewm(span=signal_window, adjust=False).mean()
    
    return macd, signal_line

def calculate_ema(df, period=20):
    """Calculates Exponential Moving Average (EMA)."""
    if df.empty or len(df) < period:
        return None
    return df['close'].ewm(span=period, adjust=False).mean()

def calculate_bollinger_bands(df, period=20, std_dev=2):
    """Calculates Bollinger Bands."""
    if df.empty or len(df) < period:
        return None, None
        
    sma = df['close'].rolling(window=period).mean()
    std = df['close'].rolling(window=period).std()
    
    upper_band = sma + (std * std_dev)
    lower_band = sma - (std * std_dev)
    
    return upper_band, lower_band
