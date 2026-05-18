from flask import Flask, jsonify, render_template, request
import numpy as np
import pandas as pd
from population import initialize_population
from fitness import evaluate_strategy
from evolution import evolve_population

app = Flask(__name__)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/run', methods=['POST'])
def run_algorithm():
    data = request.json or {}
    
    # Parameters
    POP_SIZE = int(data.get('pop_size', 50))
    GENERATIONS = int(data.get('generations', 15))
    MUTATION_RATE = float(data.get('mutation_rate', 0.1))
    MARKET_REGIME = data.get('market_regime', 'random')
    
    # Randomize for every run to simulate true stochastic behavior
    np.random.seed()

    # Synthetic data generation based on regime
    dates = pd.date_range('2020-01-01', periods=250)
    if MARKET_REGIME == 'bull':
        mu, sigma = 0.001, 0.015
    elif MARKET_REGIME == 'bear':
        mu, sigma = -0.001, 0.02
    elif MARKET_REGIME == 'volatile':
        mu, sigma = 0.000, 0.035
    else: # random
        mu, sigma = 0.000, 0.015
        
    returns = np.random.normal(mu, sigma, 250)
    # Add some sudden jumps for realism
    jumps = np.random.choice([0, 1, -1], size=250, p=[0.96, 0.02, 0.02]) * np.random.uniform(0.02, 0.05, 250)
    price = pd.Series(np.cumprod(1 + returns + jumps), index=dates)

    population = initialize_population(POP_SIZE)
    fitness_history = []
    param_history = {'ma_short': [], 'ma_long': [], 'buy_threshold': [], 'sell_threshold': []}
    best_metrics = None

    for gen in range(GENERATIONS):
        fitnesses = []
        metrics_list = []
        for strat in population:
            fitness, metrics = evaluate_strategy(strat, price)
            fitnesses.append(fitness)
            metrics_list.append(metrics)
        fitness_history.append(float(np.max(fitnesses)))
        best_idx = np.argmax(fitnesses)
        best_strategy = population[best_idx]
        best_metrics = metrics_list[best_idx]
        
        param_history['ma_short'].append(int(best_strategy.ma_short))
        param_history['ma_long'].append(int(best_strategy.ma_long))
        param_history['buy_threshold'].append(float(best_strategy.buy_threshold))
        param_history['sell_threshold'].append(float(best_strategy.sell_threshold))
        
        population = evolve_population(population, fitnesses, POP_SIZE, MUTATION_RATE)

    # Prepare response
    equity_list = best_metrics['equity_curve'].fillna(0).tolist()
    
    response = {
        'best_params': {
            'ma_short': int(best_strategy.ma_short),
            'ma_long': int(best_strategy.ma_long),
            'buy_threshold': float(best_strategy.buy_threshold),
            'sell_threshold': float(best_strategy.sell_threshold)
        },
        'performance': {
            'total_return': float(best_metrics['total_return']),
            'sharpe': float(best_metrics['sharpe']),
            'drawdown': float(best_metrics['drawdown']),
            'win_rate': float(best_metrics['win_rate']),
            'num_trades': int(best_metrics['num_trades'])
        },
        'fitness_history': fitness_history,
        'equity_curve': equity_list,
        'param_history': param_history,
        'price_data': price.tolist()
    }
    return jsonify(response)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
