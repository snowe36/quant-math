import numpy as np


def log_returns(prices):
    prices = np.asarray(prices, dtype=float)
    return np.diff(np.log(prices))
