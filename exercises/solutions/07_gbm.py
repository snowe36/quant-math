import numpy as np


def gbm_terminal(s0, mu, sigma, tenor, n_paths, seed):
    rng = np.random.default_rng(seed)
    z = rng.normal(size=n_paths)
    return s0 * np.exp((mu - 0.5 * sigma**2) * tenor + sigma * np.sqrt(tenor) * z)
