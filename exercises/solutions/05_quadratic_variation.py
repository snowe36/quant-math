import numpy as np


def quadratic_variation(path):
    path = np.asarray(path, dtype=float).reshape(-1)
    return float(np.sum(np.diff(path) ** 2))
