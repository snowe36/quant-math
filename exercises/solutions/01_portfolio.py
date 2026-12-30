import numpy as np


def portfolio_return(weights, asset_returns):
    return float(np.asarray(weights, dtype=float) @ np.asarray(asset_returns, dtype=float))


def portfolio_variance(weights, cov):
    w = np.asarray(weights, dtype=float)
    sigma = np.asarray(cov, dtype=float)
    return float(w @ sigma @ w)
