from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import login
from trading.binance_api import get_current_prices
from trading.models import TradingSignal, Trade
from trading.signals import analyze_asset

def register_view(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            return redirect('dashboard')
    else:
        form = UserCreationForm()
    return render(request, 'registration/register.html', {'form': form})

@login_required
def settings_view(request):
    return render(request, 'settings.html')

@login_required
def dashboard_view(request):
    prices = get_current_prices()
    recent_signals = TradingSignal.objects.all().order_by('-timestamp')[:5]
    recent_trades = Trade.objects.all().order_by('-timestamp')[:5]
    
    context = {
        'prices': prices,
        'recent_signals': recent_signals,
        'recent_trades': recent_trades,
    }
    return render(request, 'dashboard.html', context)

@login_required
def coin_analysis_view(request):
    symbol = request.GET.get('symbol', 'BTCUSDT').upper()
    
    analysis_data = analyze_asset(symbol)
    
    # Format TradingView symbol correctly
    tv_symbol = symbol
    if not analysis_data.get('error'):
        actual_symbol = analysis_data['symbol']
        if analysis_data.get('is_crypto'):
            tv_symbol = f"BINANCE:{actual_symbol}"
        else:
            if actual_symbol.endswith('.NS'):
                tv_symbol = f"NSE:{actual_symbol[:-3]}"
            elif actual_symbol.endswith('.BO'):
                tv_symbol = f"BSE:{actual_symbol[:-3]}"
            else:
                tv_symbol = f"NASDAQ:{actual_symbol}"
            
    context = {
        'symbol': symbol,
        'tv_symbol': tv_symbol,
        'analysis': analysis_data
    }
    return render(request, 'analysis.html', context)

@login_required
def portfolio_view(request):
    from django.shortcuts import redirect
    if request.method == 'POST':
        symbol = request.POST.get('symbol').upper()
        side = request.POST.get('side').upper()
        quantity = request.POST.get('quantity')
        price = request.POST.get('price')
        
        Trade.objects.create(
            symbol=symbol,
            side=side,
            quantity=quantity,
            price=price
        )
        return redirect('portfolio')
        
    trades = Trade.objects.all().order_by('-timestamp')
    
    total_invested = 0
    for trade in trades:
        if trade.side == 'BUY':
            total_invested += (float(trade.quantity) * float(trade.price))
        elif trade.side == 'SELL':
            total_invested -= (float(trade.quantity) * float(trade.price))
            
    context = {
        'trades': trades,
        'total_invested': round(total_invested, 2)
    }
    return render(request, 'portfolio.html', context)

@login_required
def screener_view(request):
    from trading.stock_api import get_deep_fundamentals
    from trading.ai_analysis import generate_pros_cons
    
    symbol = request.GET.get('symbol', 'HBLENGINE.NS').upper()
    
    fundamentals = get_deep_fundamentals(symbol)
    
    pros_cons = {'pros': [], 'cons': []}
    if fundamentals:
        pros_cons = generate_pros_cons(fundamentals)
        
    context = {
        'symbol': symbol,
        'fundamentals': fundamentals,
        'pros_cons': pros_cons
    }
    
    return render(request, 'screener.html', context)
