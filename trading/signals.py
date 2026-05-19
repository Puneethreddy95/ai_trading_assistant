import pandas as pd
from .binance_api import get_historical_dataframe, get_market_depth
from .stock_api import get_stock_historical_dataframe, get_stock_info, get_stock_fundamentals
from .indicators import calculate_rsi, calculate_macd, calculate_ema, calculate_bollinger_bands
from .risk_management import calculate_risk_reward
from .ai_analysis import get_ai_buy_sell_suggestion
from .news_sentiment import analyze_news_sentiment

def analyze_asset(symbol):
    """Fetches data and generates technical analysis signals."""
    is_crypto = True
    actual_symbol = symbol.upper()
    
    # 1. Try Binance
    df = get_historical_dataframe(actual_symbol, interval='1d', limit=100)
    
    # 2. Try Binance with USDT suffix if not found
    if df.empty and not actual_symbol.endswith('USDT'):
        test_symbol = actual_symbol + 'USDT'
        df = get_historical_dataframe(test_symbol, interval='1d', limit=100)
        if not df.empty:
            actual_symbol = test_symbol
            
    # 3. Try Yahoo Finance (US)
    if df.empty:
        is_crypto = False
        df = get_stock_historical_dataframe(actual_symbol, period='3mo', interval='1d')
        
    # 4. Try Yahoo Finance (India .NS)
    if df.empty:
        test_symbol = actual_symbol + '.NS'
        df = get_stock_historical_dataframe(test_symbol, period='3mo', interval='1d')
        if not df.empty:
            actual_symbol = test_symbol
            
    if df.empty:
        return {"error": "Could not fetch data for this symbol or symbol does not exist."}
        
    # Calculate Indicators
    df['rsi'] = calculate_rsi(df)
    df['macd'], df['macd_signal'] = calculate_macd(df)
    df['ema_20'] = calculate_ema(df, period=20)
    df['ema_50'] = calculate_ema(df, period=50)
    df['upper_bb'], df['lower_bb'] = calculate_bollinger_bands(df)
    
    # Calculate Support & Resistance (using 20-day local min/max)
    try:
        support_level = round(df['low'].rolling(window=20).min().iloc[-1], 2)
        resistance_level = round(df['high'].rolling(window=20).max().iloc[-1], 2)
    except:
        support_level = latest['lower_bb']
        resistance_level = latest['upper_bb']
        
    # Get the latest values
    latest = df.iloc[-1]
    current_price = latest['close']
    
    # Signal Logic
    signal = "HOLD"
    confidence = 50.0
    
    if latest['rsi'] < 30 and latest['macd'] > latest['macd_signal']:
        signal = "STRONG BUY"
        confidence = 90.0
    elif latest['macd'] > latest['macd_signal'] and current_price > latest['ema_20']:
        signal = "BUY"
        confidence = 70.0
    elif latest['rsi'] > 70 and latest['macd'] < latest['macd_signal']:
        signal = "STRONG SELL"
        confidence = 90.0
    elif latest['macd'] < latest['macd_signal'] and current_price < latest['ema_20']:
        signal = "SELL"
        confidence = 70.0
        
    # Risk/Reward
    risk_data = calculate_risk_reward(current_price, latest['lower_bb'], latest['upper_bb'])
    
    # Market Pressure
    if is_crypto:
        depth = get_market_depth(actual_symbol)
    else:
        depth = get_stock_info(actual_symbol)
        
    # Fundamentals
    fundamentals = None
    if not is_crypto:
        fundamentals = get_stock_fundamentals(actual_symbol)
        
    analysis_data = {
        "symbol": actual_symbol,
        "is_crypto": is_crypto,
        "current_price": round(current_price, 2),
        "rsi": round(latest['rsi'], 2) if not pd.isna(latest['rsi']) else "N/A",
        "macd": round(latest['macd'], 2) if not pd.isna(latest['macd']) else "N/A",
        "macd_signal": round(latest['macd_signal'], 2) if not pd.isna(latest['macd_signal']) else "N/A",
        "ema_20": round(latest['ema_20'], 2) if not pd.isna(latest['ema_20']) else "N/A",
        "signal": signal,
        "confidence": confidence,
        "stop_loss": risk_data['stop_loss'],
        "take_profit": risk_data['take_profit'],
        "risk_ratio": risk_data['ratio'],
        "support_level": support_level,
        "resistance_level": resistance_level,
        "buyers_pct": depth['buyers'],
        "sellers_pct": depth['sellers'],
        "fundamentals": fundamentals
    }
    
    # AI and News
    analysis_data['ai_insight'] = get_ai_buy_sell_suggestion(analysis_data)
    analysis_data['news'] = analyze_news_sentiment(actual_symbol)
    
    return analysis_data
