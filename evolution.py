"""
evolution.py
Implements selection, crossover, mutation, and evolution loop.
"""
import numpy as np
from population import Strategy

def select(population, fitnesses, num_selected):
    """Select top-performing strategies."""
    idx = np.argsort(fitnesses)[-num_selected:][::-1]
    return [population[i].copy() for i in idx]

def crossover(parent1, parent2):
    """Combine parameters from two parents."""
    child = Strategy(
        ma_short = np.random.choice([parent1.ma_short, parent2.ma_short]),
        ma_long = np.random.choice([parent1.ma_long, parent2.ma_long]),
        buy_threshold = np.random.choice([parent1.buy_threshold, parent2.buy_threshold]),
        sell_threshold = np.random.choice([parent1.sell_threshold, parent2.sell_threshold])
    )
    return child

def mutate(strategy, mutation_rate=0.1):
    """Randomly alter parameters."""
    if np.random.rand() < mutation_rate:
        strategy.ma_short = np.random.randint(5, 50)
    if np.random.rand() < mutation_rate:
        strategy.ma_long = np.random.randint(strategy.ma_short+1, 200)
    if np.random.rand() < mutation_rate:
        strategy.buy_threshold = np.random.uniform(0.0, 2.0)
    if np.random.rand() < mutation_rate:
        strategy.sell_threshold = np.random.uniform(-2.0, 0.0)
    return strategy

def evolve_population(population, fitnesses, pop_size, mutation_rate=0.1):
    """Create next generation."""
    num_selected = max(2, pop_size // 4)
    selected = select(population, fitnesses, num_selected)
    next_gen = []
    while len(next_gen) < pop_size:
        p1, p2 = np.random.choice(selected, 2, replace=False)
        child = crossover(p1, p2)
        child = mutate(child, mutation_rate)
        next_gen.append(child)
    return next_gen[:pop_size]
