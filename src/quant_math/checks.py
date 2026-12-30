"""Friendly checkers for notebook and exercise-file drills."""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import pandas as pd

from quant_math import stoch
from quant_math.linalg import portfolio_return, portfolio_variance
from quant_math.returns import log_returns as ref_log_returns


def _wait(name: str) -> bool:
    print(f"[WAIT] {name}: fill in YOUR CODE HERE, then re-run this cell.")
    return False


def _pass(name: str, detail: str = "") -> bool:
    extra = f" — {detail}" if detail else ""
    print(f"[PASS] {name}{extra}")
    return True


def _fail(name: str, detail: str) -> bool:
    print(f"[FAIL] {name} — {detail}")
    return False


def _call(name: str, fn: Callable, *args, **kwargs):
    if not callable(fn):
        return None, _fail(name, "define a function first")
    try:
        return fn(*args, **kwargs), None
    except NotImplementedError:
        return None, _wait(name)
    except Exception as exc:  # noqa: BLE001 - student code can raise anything
        return None, _fail(name, f"{type(exc).__name__}: {exc}")


def check_log_returns(fn: Callable) -> bool:
    name = "log_returns"
    prices = pd.Series([100.0, 110.0, 121.0])
    got, err = _call(name, fn, prices)
    if err is not None:
        return err
    expected = ref_log_returns(prices)
    try:
        np.testing.assert_allclose(np.asarray(got, dtype=float), expected.to_numpy(), rtol=1e-10)
    except AssertionError:
        return _fail(name, "values should match log(S_t) - log(S_{t-1})")
    return _pass(name, "log returns add up to the total log move")


def check_portfolio_return(fn: Callable) -> bool:
    name = "portfolio_return"
    w = np.array([0.6, 0.4])
    r = np.array([0.01, -0.02])
    got, err = _call(name, fn, w, r)
    if err is not None:
        return err
    expected = portfolio_return(w, r)
    if not np.isclose(float(got), expected):
        return _fail(name, f"expected {expected:.6f}, got {got}")
    return _pass(name, "this is the inner product w · r")


def check_portfolio_variance(fn: Callable) -> bool:
    name = "portfolio_variance"
    w = np.array([0.6, 0.4])
    cov = np.array([[0.04, 0.01], [0.01, 0.09]])
    got, err = _call(name, fn, w, cov)
    if err is not None:
        return err
    expected = portfolio_variance(w, cov)
    if not np.isclose(float(got), expected):
        return _fail(name, f"expected {expected:.6f}, got {got}")
    return _pass(name, "this is the quadratic form wᵀ Σ w")


def check_quadratic_variation(fn: Callable) -> bool:
    name = "quadratic_variation"
    path = np.array([0.0, 0.5, 0.2, 0.7])
    got, err = _call(name, fn, path)
    if err is not None:
        return err
    expected = stoch.quadratic_variation(path)
    if not np.isclose(float(got), expected):
        return _fail(name, "sum the squared increments, (Δx)^2")
    _, W = stoch.brownian_paths(1, 2000, seed=4)
    got_bm, err = _call(name, fn, W[0])
    if err is not None:
        return err
    if abs(float(got_bm) - 1.0) > 0.15:
        return _fail(name, f"Brownian QV on [0,1] should be near 1, got {float(got_bm):.3f}")
    return _pass(name, f"toy path ok; Brownian QV ≈ {float(got_bm):.3f}")


def check_ito_W_dW(fn: Callable) -> bool:
    name = "ito_W_dW"
    _, W = stoch.brownian_paths(1, 4000, seed=9)
    path = W[0]
    got, err = _call(name, fn, path)
    if err is not None:
        return err
    expected = 0.5 * (path[-1] ** 2 - 1.0)
    if abs(float(got) - expected) > 0.05:
        return _fail(
            name,
            "use left endpoints: sum W_{t_i} ΔW_i, which should land near (W_T^2 - T)/2",
        )
    return _pass(name, f"left sum ≈ {float(got):.3f}, identity ≈ {expected:.3f}")


def check_gbm_terminal(fn: Callable) -> bool:
    name = "gbm_terminal"
    got, err = _call(name, fn, 100.0, 0.05, 0.2, 1.0, 20_000, 3)
    if err is not None:
        return err
    arr = np.asarray(got, dtype=float).reshape(-1)
    if arr.size < 1000:
        return _fail(name, "return an array of terminal prices, one per path")
    if np.any(arr <= 0):
        return _fail(name, "GBM prices must stay positive")
    target = 100.0 * np.exp(0.05)
    if abs(arr.mean() - target) / target > 0.03:
        return _fail(name, "mean terminal price should be near S0 exp(μT); keep the −½σ² correction")
    return _pass(name, f"mean S_T ≈ {arr.mean():.2f}, target {target:.2f}")


def check_bs_call(fn: Callable) -> bool:
    name = "bs_call"
    got, err = _call(name, fn, 100.0, 100.0, 1.0, 0.05, 0.2)
    if err is not None:
        return err
    expected = stoch.bs_call(100.0, 100.0, 1.0, 0.05, 0.2)
    if not np.isclose(float(got), expected, rtol=1e-4, atol=1e-4):
        return _fail(name, f"ATM 1y call should be near {expected:.4f}, got {got}")
    return _pass(name, f"call ≈ {float(got):.4f}")


def check_mc_call(fn: Callable) -> bool:
    name = "mc_call"
    got, err = _call(name, fn, 100.0, 100.0, 1.0, 0.05, 0.2, 40_000, 11)
    if err is not None:
        return err
    expected = stoch.bs_call(100.0, 100.0, 1.0, 0.05, 0.2)
    if abs(float(got) - expected) > 0.25:
        return _fail(name, f"Monte Carlo should land near Black–Scholes {expected:.3f}, got {got}")
    return _pass(name, f"MC ≈ {float(got):.3f}, BS ≈ {expected:.3f}")
