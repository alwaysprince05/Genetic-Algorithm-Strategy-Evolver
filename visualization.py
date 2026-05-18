"""
visualization.py
Functions for plotting results.
"""
import matplotlib.pyplot as plt

def plot_fitness(fitness_history):
    plt.figure(figsize=(8,4))
    plt.plot(fitness_history)
    plt.title('Fitness over Generations')
    plt.xlabel('Generation')
    plt.ylabel('Fitness')
    plt.grid()
    plt.show()

def plot_equity_curve(equity_curve):
    plt.figure(figsize=(8,4))
    plt.plot(equity_curve)
    plt.title('Best Strategy Equity Curve')
    plt.xlabel('Time')
    plt.ylabel('Equity')
    plt.grid()
    plt.show()

def plot_parameter_evolution(param_history):
    plt.figure(figsize=(8,4))
    for param, values in param_history.items():
        plt.plot(values, label=param)
    plt.title('Parameter Evolution')
    plt.xlabel('Generation')
    plt.ylabel('Value')
    plt.legend()
    plt.grid()
    plt.show()


def plot_all(fitness_history, equity_curve, param_history):
    """Plot all graphs together in one figure with subplots."""
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(3, 1, figsize=(10, 12))

    # Fitness over generations
    axs[0].plot(fitness_history)
    axs[0].set_title('Fitness over Generations')
    axs[0].set_xlabel('Generation')
    axs[0].set_ylabel('Fitness')
    axs[0].grid()

    # Equity curve
    axs[1].plot(equity_curve)
    axs[1].set_title('Best Strategy Equity Curve')
    axs[1].set_xlabel('Time')
    axs[1].set_ylabel('Equity')
    axs[1].grid()

    # Parameter evolution
    for param, values in param_history.items():
        axs[2].plot(values, label=param)
    axs[2].set_title('Parameter Evolution')
    axs[2].set_xlabel('Generation')
    axs[2].set_ylabel('Value')
    axs[2].legend()
    axs[2].grid()

    plt.tight_layout()
    plt.show()
