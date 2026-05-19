# Risk management system and portfolio tracker
import pandas as pd

def check_risk_limits(trade_proposal):
    pass

def calculate_risk_reward(current_price, lower_bb, upper_bb):
    """Calculates Stop Loss, Take Profit, and Risk/Reward Ratio based on Bollinger Bands."""
    if pd.isna(lower_bb) or pd.isna(upper_bb) or current_price <= 0:
        return {"stop_loss": 0, "take_profit": 0, "ratio": "N/A"}
        
    stop_loss = round(lower_bb * 0.99, 2) # slightly below lower band
    take_profit = round(upper_bb * 0.99, 2) # slightly below upper band
    
    risk = current_price - stop_loss
    reward = take_profit - current_price
    
    if risk <= 0 or reward <= 0:
        return {"stop_loss": stop_loss, "take_profit": take_profit, "ratio": "1:1"}
        
    ratio = round(reward / risk, 1)
    return {"stop_loss": stop_loss, "take_profit": take_profit, "ratio": f"1:{ratio}"}
