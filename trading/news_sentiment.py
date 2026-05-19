import yfinance as yf
import os
from openai import OpenAI

def analyze_news_sentiment(symbol):
    """Fetches recent news and analyzes sentiment via OpenAI."""
    api_key = os.environ.get("OPENAI_API_KEY")
    
    # Clean symbol for yfinance if it's Binance crypto
    yf_symbol = symbol.replace('USDT', '-USD') if symbol.endswith('USDT') else symbol
    
    try:
        ticker = yf.Ticker(yf_symbol)
        news_items = ticker.news
        if not news_items:
            return {"sentiment": "Neutral", "score": 50, "headline": "No recent news found."}
            
        headlines = [item['title'] for item in news_items[:3]]
        combined_news = " | ".join(headlines)
        
        if not api_key:
            return {"sentiment": "Neutral", "score": 50, "headline": headlines[0]}
            
        client = OpenAI(api_key=api_key)
        prompt = f"""
        Act as a market sentiment analyzer. Read the following recent headlines for {symbol}:
        "{combined_news}"
        
        What is the overall sentiment? Respond with EXACTLY one word: BULLISH, BEARISH, or NEUTRAL.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=10
        )
        
        sentiment = response.choices[0].message.content.strip().upper()
        
        score = 50
        if "BULL" in sentiment:
            score = 80
            sentiment = "Bullish"
        elif "BEAR" in sentiment:
            score = 20
            sentiment = "Bearish"
        else:
            sentiment = "Neutral"
            
        return {"sentiment": sentiment, "score": score, "headline": headlines[0]}
        
    except Exception as e:
        return {"sentiment": "Neutral", "score": 50, "headline": "Error fetching news sentiment."}
