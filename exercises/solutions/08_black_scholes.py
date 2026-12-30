import numpy as np
from scipy.stats import norm


def bs_call(spot, strike, tenor, rate, sigma):
    vol_sqrt = sigma * np.sqrt(tenor)
    d1 = (np.log(spot / strike) + (rate + 0.5 * sigma**2) * tenor) / vol_sqrt
    d2 = d1 - vol_sqrt
    return float(spot * norm.cdf(d1) - strike * np.exp(-rate * tenor) * norm.cdf(d2))


def mc_call(spot, strike, tenor, rate, sigma, n_paths, seed):
    rng = np.random.default_rng(seed)
    z = rng.normal(size=n_paths)
    terminal = spot * np.exp((rate - 0.5 * sigma**2) * tenor + sigma * np.sqrt(tenor) * z)
    payoff = np.maximum(terminal - strike, 0.0)
    return float(np.exp(-rate * tenor) * payoff.mean())
