"""
fitness.py
Functions to evaluate trading strategies.
"""
import numpy as np
import pandas as pd

def evaluate_strategy(strategy, price_series):
    """
    Simulate trading and compute total return, Sharpe ratio, drawdown penalty.
    Returns: fitness, metrics dict
    """
    # Calculate moving averages
    ma_short = price_series.rolling(strategy.ma_short).mean()
    ma_long = price_series.rolling(strategy.ma_long).mean()
    signal = (ma_short - ma_long)
    
    # Generate positions
    positions = np.where(signal > strategy.buy_threshold, 1,
                         np.where(signal < strategy.sell_threshold, -1, 0))
    returns = price_series.pct_change().shift(-1)
    strat_returns = returns * positions
    equity_curve = (1 + strat_returns.fillna(0)).cumprod()
    
    total_return = equity_curve.iloc[-1] - 1
    sharpe = np.mean(strat_returns) / (np.std(strat_returns) + 1e-8) * np.sqrt(252)
    drawdown = np.max(np.maximum.accumulate(equity_curve) - equity_curve)
    
    # Calculate win rate and trade count
    # A trade occurs when position changes. We can count non-zero strat_returns as active days, 
    # but for simplicity, let's just count days with positive returns vs negative returns when holding a position.
    active_returns = strat_returns[positions != 0]
    num_trades = np.sum(np.abs(np.diff(positions)) > 0) # Count position changes
    win_rate = np.sum(active_returns > 0) / (len(active_returns) + 1e-8)
    
    # Fitness: maximize return & sharpe, penalize drawdown
    fitness = total_return + 0.5 * sharpe - 0.5 * drawdown
    metrics = {
        'total_return': total_return,
        'sharpe': sharpe,
        'drawdown': drawdown,
        'win_rate': win_rate,
        'num_trades': num_trades,
        'equity_curve': equity_curve
    }
    return fitness, metrics
