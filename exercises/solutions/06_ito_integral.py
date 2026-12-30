import numpy as np


def ito_W_dW(path):
    path = np.asarray(path, dtype=float).reshape(-1)
    return float(np.sum(path[:-1] * np.diff(path)))
