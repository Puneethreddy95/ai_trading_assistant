import yfinance as yf
import pandas as pd

def get_stock_historical_dataframe(symbol, period='3mo', interval='1d'):
    """Fetches historical data for traditional stocks using yfinance."""
    try:
        ticker = yf.Ticker(symbol)
        df = ticker.history(period=period, interval=interval)
        
        if df.empty:
            return pd.DataFrame()
            
        # yfinance returns a DataFrame with DatetimeIndex and columns: Open, High, Low, Close, Volume, etc.
        # Let's standardize it to match our binance_api output format (lowercase columns)
        df = df.rename(columns={
            'Open': 'open',
            'High': 'high',
            'Low': 'low',
            'Close': 'close',
            'Volume': 'volume'
        })
        
        return df[['open', 'high', 'low', 'close', 'volume']]
    except Exception as e:
        print(f"Error fetching stock data for {symbol}: {e}")
        return pd.DataFrame()

def get_stock_info(symbol):
    """Fetches market pressure (recommendation) for stocks."""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        rec = info.get('recommendationKey', 'none').lower()
        
        # Translate to pseudo buyer/seller percentage
        if 'buy' in rec:
            return {"buyers": 75, "sellers": 25}
        elif 'sell' in rec:
            return {"buyers": 25, "sellers": 75}
        else:
            return {"buyers": 50, "sellers": 50}
    except Exception as e:
        return {"buyers": 50, "sellers": 50}

def get_stock_fundamentals(symbol):
    """Fetches company details and balance sheet metrics."""
    try:
        ticker = yf.Ticker(symbol)
        info = ticker.info
        
        # Format large numbers for readability
        def format_currency(value):
            if not value: return "N/A"
            if value >= 1_000_000_000:
                return f"${round(value / 1_000_000_000, 2)}B"
            elif value >= 1_000_000:
                return f"${round(value / 1_000_000, 2)}M"
            return f"${value}"

        summary = info.get("longBusinessSummary", "No company summary available.")
        if len(summary) > 500:
            summary = summary[:500] + "..."

        return {
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "summary": summary,
            "market_cap": format_currency(info.get("marketCap")),
            "total_revenue": format_currency(info.get("totalRevenue")),
            "gross_profits": format_currency(info.get("grossProfits")),
            "total_debt": format_currency(info.get("totalDebt")),
            "ebitda": format_currency(info.get("ebitda")),
            "operating_margins": f"{round(info.get('operatingMargins', 0) * 100, 2)}%" if info.get('operatingMargins') else "N/A"
        }
    except Exception as e:
        print(f"Error fetching fundamentals for {symbol}: {e}")
        return None

import requests
from bs4 import BeautifulSoup

def scrape_screener_in(symbol):
    """Scrapes screener.in as a fallback when yfinance lacks data for Indian stocks."""
    try:
        clean_symbol = symbol.replace('.NS', '').replace('.BO', '')
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        
        # 1. Search for the actual company slug (since HBLPOWER -> HBLENGINE)
        search_url = f"https://www.screener.in/api/company/search/?q={clean_symbol}"
        search_res = requests.get(search_url, headers=headers, timeout=5)
        if search_res.status_code != 200 or not search_res.json():
            return None
            
        company_url_slug = search_res.json()[0]['url']
        full_url = f"https://www.screener.in{company_url_slug}"
        
        # 2. Fetch the company dashboard
        page = requests.get(full_url, headers=headers, timeout=5)
        soup = BeautifulSoup(page.text, 'html.parser')
        
        # 3. Extract Ratios
        ratios = {}
        ratio_div = soup.find('div', class_='company-ratios')
        if ratio_div:
            for li in ratio_div.find_all('li'):
                name_el = li.find('span', class_='name')
                val_el = li.find('span', class_='number')
                if name_el and val_el:
                    ratios[name_el.text.strip()] = val_el.text.strip()
                    
        # Map to our standard dictionary
        std_ratios = {
            "market_cap": ratios.get("Market Cap", "-"),
            "current_price": ratios.get("Current Price", "-"),
            "high_low": ratios.get("High / Low", "-"),
            "pe": ratios.get("Stock P/E", "-"),
            "book_value": ratios.get("Book Value", "-"),
            "dividend_yield": ratios.get("Dividend Yield", "-") + "%" if ratios.get("Dividend Yield") else "-",
            "roce": ratios.get("ROCE", "-") + "%" if ratios.get("ROCE") else "-", 
            "roe": ratios.get("ROE", "-") + "%" if ratios.get("ROE") else "-",
            "face_value": ratios.get("Face Value", "-")
        }
        
        # 4. Extract Tables Helper
        def extract_table(section_id):
            section = soup.find('section', id=section_id)
            if not section: return {'columns': [], 'rows': []}
            
            table = section.find('table')
            if not table: return {'columns': [], 'rows': []}
            
            # Extract headers (reverse to match newest first like yfinance)
            headers = [th.text.strip() for th in table.find('thead').find_all('th') if th.text.strip() != '']
            headers.reverse()
            
            rows = []
            for tr in table.find('tbody').find_all('tr'):
                tds = tr.find_all('td')
                if len(tds) > 1:
                    name = tds[0].text.replace('+', '').replace('\xa0', '').strip()
                    values = [td.text.strip() for td in tds[1:]]
                    values.reverse()
                    rows.append({'name': name, 'values': values, 'raw': values})
                    
            return {'columns': headers, 'rows': rows}

        pl_data = extract_table('profit-loss')
        bs_data = extract_table('balance-sheet')
        
        summary = ""
        about_div = soup.find('div', class_='about')
        if about_div and about_div.find('p'):
            summary = about_div.find('p').text.strip()

        return {
            'symbol': symbol,
            'name': search_res.json()[0]['name'],
            'summary': summary,
            'ratios': std_ratios,
            'pl_data': pl_data,
            'bs_data': bs_data
        }
    except Exception as e:
        print(f"Screener.in scraping failed: {e}")
        return None

def get_deep_fundamentals(symbol):
    """Fetches comprehensive financial data for the Screener page."""
    try:
        # --- INDIAN STOCK OVERRIDE ---
        # yfinance v1.3.0 has a known threading deadlock when calling .financials or .info on certain 
        # missing/delisted Indian stocks. Screener.in is strictly better for Indian stocks anyway.
        if symbol.endswith('.NS') or symbol.endswith('.BO'):
            print(f"Indian stock detected ({symbol}), routing to Screener.in...")
            screener_data = scrape_screener_in(symbol)
            if screener_data:
                return screener_data
            else:
                print("Screener.in scraping failed. Bypassing yfinance to avoid deadlock.")
                return {
                    'symbol': symbol,
                    'name': symbol.replace('.NS', ''),
                    'summary': "Financial data could not be fetched from Screener.in.",
                    'ratios': {},
                    'pl_data': {'columns': [], 'rows': []},
                    'bs_data': {'columns': [], 'rows': []}
                }
        # --------------------------
        
        ticker = yf.Ticker(symbol)
        info = ticker.info
        fast = ticker.fast_info
        
        pl_df = ticker.financials
        
        def fmt_cr(value):
            if pd.isna(value) or value is None or value == "-": return "-"
            try:
                if symbol.endswith(".NS") or symbol.endswith(".BO"):
                    return f"{round(float(value) / 10000000, 2)}" # Rs. Crores
                else:
                    return f"{round(float(value) / 1000000, 2)}" # USD Millions
            except:
                return "-"

        market_cap, current_price, high_52, low_52 = "-", "-", "-", "-"
        try: 
            market_cap = info.get("marketCap") or fast.get("marketCap", "-")
        except: 
            pass
            
        try: 
            current_price = info.get("currentPrice") or info.get("regularMarketPrice") or fast.get("lastPrice", "-")
        except: 
            pass
            
        try: 
            high_52 = info.get('fiftyTwoWeekHigh') or fast.get("yearHigh", "-")
            low_52 = info.get('fiftyTwoWeekLow') or fast.get("yearLow", "-")
        except: 
            pass
        
        ratios = {
            "market_cap": fmt_cr(market_cap) if market_cap != "-" else "-",
            "current_price": round(current_price, 2) if current_price != "-" else "-",
            "high_low": f"{round(high_52, 2) if high_52 != '-' else '-'}/{round(low_52, 2) if low_52 != '-' else '-'}",
            "pe": round(info.get("trailingPE", 0), 2) if info.get("trailingPE") else "-",
            "book_value": info.get("bookValue", "-"),
            "dividend_yield": f"{round(info.get('dividendYield', 0)*100, 2)}%" if info.get("dividendYield") else "-",
            "roce": f"{round(info.get('returnOnAssets', 0)*100, 2)}%" if info.get("returnOnAssets") else "-", 
            "roe": f"{round(info.get('returnOnEquity', 0)*100, 2)}%" if info.get("returnOnEquity") else "-",
            "face_value": "-" 
        }
            
        pl_data = {'columns': [], 'rows': []}
        if pl_df is not None and not pl_df.empty:
            columns = [str(c.year) for c in pl_df.columns]
            pl_data['columns'] = columns[::-1]
            
            def extract_row(name, df_keys):
                for k in df_keys:
                    if k in pl_df.index:
                        vals = pl_df.loc[k].tolist()[::-1]
                        return {'name': name, 'values': [fmt_cr(v) for v in vals], 'raw': vals}
                return {'name': name, 'values': ["-" for _ in columns], 'raw': [0 for _ in columns]}
                
            pl_data['rows'] = [
                extract_row('Sales', ['Total Revenue', 'Operating Revenue']),
                extract_row('Expenses', ['Total Operating Expenses', 'Operating Expense']),
                extract_row('Operating Profit', ['Operating Income']),
                extract_row('Interest', ['Interest Expense']),
                extract_row('Depreciation', ['Reconciled Depreciation', 'Depreciation']),
                extract_row('Profit before tax', ['Pretax Income']),
                extract_row('Tax', ['Tax Provision']),
                extract_row('Net Profit', ['Net Income'])
            ]

        bs_df = ticker.balance_sheet
        bs_data = {'columns': [], 'rows': []}
        if bs_df is not None and not bs_df.empty:
            columns = [str(c.year) for c in bs_df.columns]
            bs_data['columns'] = columns[::-1]
            
            def extract_bs_row(name, df_keys):
                for k in df_keys:
                    if k in bs_df.index:
                        vals = bs_df.loc[k].tolist()[::-1]
                        return {'name': name, 'values': [fmt_cr(v) for v in vals]}
                return {'name': name, 'values': ["-" for _ in columns]}
                
            bs_data['rows'] = [
                extract_bs_row('Equity Capital', ['Common Stock', 'Ordinary Shares Number']),
                extract_bs_row('Reserves', ['Retained Earnings']),
                extract_bs_row('Borrowings', ['Total Debt']),
                extract_bs_row('Other Liabilities', ['Total Liabilities Net Minority Interest']),
                extract_bs_row('Total Liabilities', ['Total Liabilities Net Minority Interest']),
                extract_bs_row('Fixed Assets', ['Net PPE']),
                extract_bs_row('Investments', ['Investments And Advances']),
                extract_bs_row('Total Assets', ['Total Assets'])
            ]
            
        return {
            'symbol': symbol,
            'name': info.get('longName', symbol),
            'summary': info.get('longBusinessSummary', 'No summary available.'),
            'ratios': ratios,
            'pl_data': pl_data,
            'bs_data': bs_data
        }
    except Exception as e:
        print(f"Error fetching deep fundamentals: {e}")
        return None
