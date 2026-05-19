import os
from openai import OpenAI

def get_ai_buy_sell_suggestion(analysis_data):
    """Uses OpenAI to provide human-readable insight into the technical data."""
    api_key = os.environ.get("OPENAI_API_KEY")
    
    # Add fundamental context if available
    fundamentals_context = ""
    fallback_fundamentals = ""
    if analysis_data.get('fundamentals'):
        f = analysis_data['fundamentals']
        fundamentals_context = f"\nCompany Fundamentals:\n- Sector: {f['sector']} ({f['industry']})\n- Market Cap: {f['market_cap']}\n- Revenue: {f['total_revenue']} | Debt: {f['total_debt']}\n"
        fallback_fundamentals = f" For context, this is a {f['sector']} company with a {f['market_cap']} market cap, generating {f['total_revenue']} in revenue against {f['total_debt']} in debt."

    if not api_key:
        return f"OpenAI API key not configured. The math suggests this is a {analysis_data['signal']} opportunity based on current momentum and Risk/Reward.{fallback_fundamentals}"
        
    try:
        client = OpenAI(api_key=api_key)
        
        prompt = f"""
        Act as an expert Wall Street quant trader. I am analyzing {analysis_data['symbol']} (Current Price: {analysis_data['current_price']}).
        {fundamentals_context}
        Technical Indicators:
        - RSI (14): {analysis_data['rsi']}
        - MACD: {analysis_data['macd']} (Signal Line: {analysis_data['macd_signal']})
        - 20 EMA: {analysis_data['ema_20']}
        - Buyer Pressure: {analysis_data.get('buyers_pct', 50)}% vs Seller Pressure: {analysis_data.get('sellers_pct', 50)}%
        - Risk/Reward Ratio based on Bollinger Bands: {analysis_data.get('risk_ratio', '1:1')}
        
        Our algorithmic consensus is a {analysis_data['signal']}.
        
        Write a punchy, 2-3 sentence insight summarizing this setup. Be professional, slightly intense, and highly actionable. Don't use bullet points.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100
        )
        
        return response.choices[0].message.content.strip()
    except Exception as e:
        return f"AI Insight temporarily unavailable: {e}"

def generate_pros_cons(fundamentals):
    """Uses OpenAI to generate pros, cons, and a risk assessment based on fundamental data."""
    api_key = os.environ.get("OPENAI_API_KEY")
    
    # Fallback if no API key (Simulated AI)
    if not api_key:
        ratios = fundamentals.get('ratios', {})
        pe = ratios.get('pe', '-')
        roce = ratios.get('roce', '-')
        
        # Simulated risk assessment logic
        risk_level = "Moderate"
        risk_text = "The company's financial profile presents a balanced risk-to-reward ratio."
        
        try:
            pe_val = float(str(pe).replace(',', '')) if pe != '-' else 15.0
            roce_val = float(str(roce).replace('%', '')) if roce != '-' else 15.0
            
            if pe_val > 40 and roce_val < 10:
                risk_level = "High"
                risk_text = f"The stock carries elevated risk due to its high valuation (P/E {pe}) combined with lower capital efficiency (ROCE {roce}). Investors should be cautious of potential price corrections."
            elif pe_val < 20 and roce_val > 20:
                risk_level = "Low"
                risk_text = f"The risk profile appears favorable. Strong capital returns (ROCE {roce}) and a reasonable valuation (P/E {pe}) provide a solid margin of safety for long-term investors."
            elif pe_val > 30:
                risk_text = f"Valuation risk is present. While the underlying business may be stable, the premium multiple (P/E {pe}) limits upside potential."
        except:
            pass
            
        return {
            'pros': ["Steady market presence and stable operational history.", f"Recent return on capital is reported at {roce}."],
            'cons': [f"Current valuation sits at a P/E of {pe}.", "Subject to broader macroeconomic sector risks."],
            'risk_assessment': f"**{risk_level} Risk Profile:** {risk_text} (Note: This is an algorithmic estimation generated without an OpenAI API key)."
        }
        
    try:
        client = OpenAI(api_key=api_key)
        
        # We pass a summary of ratios and P&L to the AI
        ratios = fundamentals.get('ratios', {})
        pl_rows = fundamentals.get('pl_data', {}).get('rows', [])
        
        prompt = f"""
        Act as an expert equity research analyst and risk manager. Analyze the following fundamental metrics for {fundamentals.get('symbol')}.
        
        Ratios:
        P/E: {ratios.get('pe')}
        Market Cap: {ratios.get('market_cap')}
        Dividend Yield: {ratios.get('dividend_yield')}
        ROCE: {ratios.get('roce')}
        ROE: {ratios.get('roe')}
        
        Profit & Loss:
        {str([{'name': r['name'], 'values': r['values']} for r in pl_rows])}
        
        Task:
        1. Generate exactly 2 short 'Pros' and 2 short 'Cons' regarding its financial health and valuation. Keep each point to one sentence.
        2. Generate a 'Risk Assessment' paragraph (3-4 sentences) that predicts the overall risk of investing in these shares based on the provided metrics (e.g., debt, profitability trends, valuation).
        
        Format your response EXACTLY as a JSON object with three keys: "pros" (list of strings), "cons" (list of strings), and "risk_assessment" (string).
        Do not include markdown formatting like ```json.
        """
        
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=400
        )
        
        import json
        content = response.choices[0].message.content.strip()
        
        # Clean potential markdown
        if content.startswith("```json"):
            content = content[7:]
        if content.endswith("```"):
            content = content[:-3]
            
        result = json.loads(content)
        return {
            'pros': result.get('pros', ['Solid financials.']),
            'cons': result.get('cons', ['High valuation.']),
            'risk_assessment': result.get('risk_assessment', 'Risk assessment could not be generated cleanly.')
        }
    except Exception as e:
        print(f"Error generating pros/cons/risk: {e}")
        return {
            'pros': ["Data looks generally stable, but verify manually."],
            'cons': ["Could not generate specific cons due to an error."],
            'risk_assessment': "An error occurred while generating the risk prediction."
        }
