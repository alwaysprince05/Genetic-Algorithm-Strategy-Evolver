"""
main.py
Main script to run the genetic algorithm trading strategy evolver.
"""
import numpy as np
import pandas as pd
from population import initialize_population
from fitness import evaluate_strategy
from evolution import evolve_population
from visualization import plot_fitness, plot_equity_curve, plot_parameter_evolution, plot_all

# --- Parameters ---
POP_SIZE = 50
GENERATIONS = 30
MUTATION_RATE = 0.1
np.random.seed(42)

# --- Data (synthetic for demo) ---
dates = pd.date_range('2020-01-01', periods=500)
price = pd.Series(np.cumprod(1 + np.random.normal(0, 0.01, 500)), index=dates)

# --- Initialize ---
population = initialize_population(POP_SIZE)
fitness_history = []
best_metrics = None
param_history = {'ma_short': [], 'ma_long': [], 'buy_threshold': [], 'sell_threshold': []}

for gen in range(GENERATIONS):
    fitnesses = []
    metrics_list = []
    for strat in population:
        fitness, metrics = evaluate_strategy(strat, price)
        fitnesses.append(fitness)
        metrics_list.append(metrics)
    fitness_history.append(np.max(fitnesses))
    best_idx = np.argmax(fitnesses)
    best_strategy = population[best_idx]
    best_metrics = metrics_list[best_idx]
    # Track parameter evolution
    param_history['ma_short'].append(best_strategy.ma_short)
    param_history['ma_long'].append(best_strategy.ma_long)
    param_history['buy_threshold'].append(best_strategy.buy_threshold)
    param_history['sell_threshold'].append(best_strategy.sell_threshold)
    # Evolve
    population = evolve_population(population, fitnesses, POP_SIZE, MUTATION_RATE)

# --- Output ---
print('Best Strategy Parameters:')
print(f"MA Short: {best_strategy.ma_short}")
print(f"MA Long: {best_strategy.ma_long}")
print(f"Buy Threshold: {best_strategy.buy_threshold:.3f}")
print(f"Sell Threshold: {best_strategy.sell_threshold:.3f}")
print('Performance:')
print(f"Total Return: {best_metrics['total_return']:.2%}")
print(f"Sharpe Ratio: {best_metrics['sharpe']:.2f}")
print(f"Drawdown: {best_metrics['drawdown']:.2%}")

# --- Visualization ---
plot_all(fitness_history, best_metrics['equity_curve'], param_history)
