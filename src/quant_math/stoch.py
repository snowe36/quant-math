"""Reference implementations for the stochastic-calculus notebooks."""

from __future__ import annotations

import numpy as np
from scipy.stats import norm


def brownian_paths(
    n_paths: int,
    n_steps: int,
    t_end: float = 1.0,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    dt = t_end / n_steps
    dW = rng.normal(0.0, np.sqrt(dt), size=(n_paths, n_steps))
    W = np.concatenate([np.zeros((n_paths, 1)), np.cumsum(dW, axis=1)], axis=1)
    t = np.linspace(0.0, t_end, n_steps + 1)
    return t, W


def quadratic_variation(path: np.ndarray) -> float:
    path = np.asarray(path, dtype=float).reshape(-1)
    return float(np.sum(np.diff(path) ** 2))


def ito_left_sum(integrand: np.ndarray, dW: np.ndarray) -> float:
    integrand = np.asarray(integrand, dtype=float).reshape(-1)
    dW = np.asarray(dW, dtype=float).reshape(-1)
    if integrand.shape != dW.shape:
        raise ValueError("integrand and dW must have the same length")
    return float(np.sum(integrand * dW))


def ito_W_dW(path: np.ndarray) -> float:
    path = np.asarray(path, dtype=float).reshape(-1)
    return ito_left_sum(path[:-1], np.diff(path))


def gbm_paths(
    s0: float,
    mu: float,
    sigma: float,
    n_paths: int,
    n_steps: int,
    t_end: float = 1.0,
    seed: int = 0,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(seed)
    dt = t_end / n_steps
    z = rng.normal(size=(n_paths, n_steps))
    increments = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z
    log_s = np.log(s0) + np.cumsum(increments, axis=1)
    paths = np.concatenate([np.full((n_paths, 1), s0), np.exp(log_s)], axis=1)
    t = np.linspace(0.0, t_end, n_steps + 1)
    return t, paths


def bs_call(spot: float, strike: float, tenor: float, rate: float, sigma: float) -> float:
    if tenor <= 0:
        return float(max(spot - strike, 0.0))
    if sigma <= 0:
        return float(max(spot - strike * np.exp(-rate * tenor), 0.0))
    vol_sqrt = sigma * np.sqrt(tenor)
    d1 = (np.log(spot / strike) + (rate + 0.5 * sigma**2) * tenor) / vol_sqrt
    d2 = d1 - vol_sqrt
    return float(spot * norm.cdf(d1) - strike * np.exp(-rate * tenor) * norm.cdf(d2))


def bs_put(spot: float, strike: float, tenor: float, rate: float, sigma: float) -> float:
    call = bs_call(spot, strike, tenor, rate, sigma)
    return float(call - spot + strike * np.exp(-rate * tenor))


def mc_call(
    spot: float,
    strike: float,
    tenor: float,
    rate: float,
    sigma: float,
    n_paths: int = 50_000,
    seed: int = 0,
) -> float:
    rng = np.random.default_rng(seed)
    z = rng.normal(size=n_paths)
    terminal = spot * np.exp((rate - 0.5 * sigma**2) * tenor + sigma * np.sqrt(tenor) * z)
    payoff = np.maximum(terminal - strike, 0.0)
    return float(np.exp(-rate * tenor) * payoff.mean())
