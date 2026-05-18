"""
population.py
Defines the Strategy class and functions for population initialization.
"""
import numpy as np

class Strategy:
    """
    Represents a trading strategy with parameters:
    - moving average windows
    - buy/sell thresholds
    """
    def __init__(self, ma_short, ma_long, buy_threshold, sell_threshold):
        self.ma_short = ma_short
        self.ma_long = ma_long
        self.buy_threshold = buy_threshold
        self.sell_threshold = sell_threshold

    def copy(self):
        return Strategy(self.ma_short, self.ma_long, self.buy_threshold, self.sell_threshold)

def random_strategy():
    """Generate a random strategy."""
    ma_short = np.random.randint(5, 50)
    ma_long = np.random.randint(ma_short+1, 200)
    buy_threshold = np.random.uniform(0.0, 2.0)
    sell_threshold = np.random.uniform(-2.0, 0.0)
    return Strategy(ma_short, ma_long, buy_threshold, sell_threshold)

def initialize_population(size):
    """Create a list of random strategies."""
    return [random_strategy() for _ in range(size)]
