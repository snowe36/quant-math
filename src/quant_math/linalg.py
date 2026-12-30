"""Linear-algebra helpers written to match the notebook derivations."""

from __future__ import annotations

import numpy as np
import pandas as pd


def portfolio_return(weights: np.ndarray, asset_returns: np.ndarray) -> float:
    w = np.asarray(weights, dtype=float)
    r = np.asarray(asset_returns, dtype=float)
    return float(w @ r)


def portfolio_variance(weights: np.ndarray, cov: np.ndarray) -> float:
    w = np.asarray(weights, dtype=float)
    sigma = np.asarray(cov, dtype=float)
    return float(w @ sigma @ w)


def sample_covariance(returns: pd.DataFrame) -> pd.DataFrame:
    x = returns.to_numpy(dtype=float)
    x = x - x.mean(axis=0, keepdims=True)
    n = x.shape[0]
    cov = (x.T @ x) / (n - 1)
    return pd.DataFrame(cov, index=returns.columns, columns=returns.columns)


def pca_from_covariance(cov: pd.DataFrame) -> tuple[pd.Series, pd.DataFrame]:
    eigvals, eigvecs = np.linalg.eigh(cov.to_numpy(dtype=float))
    order = np.argsort(eigvals)[::-1]
    eigvals = eigvals[order]
    eigvecs = eigvecs[:, order]
    # Eigenvector signs are arbitrary; flip each so the largest |loading| is positive.
    for j in range(eigvecs.shape[1]):
        k = int(np.argmax(np.abs(eigvecs[:, j])))
        if eigvecs[k, j] < 0:
            eigvecs[:, j] *= -1
    explained = pd.Series(eigvals / eigvals.sum(), index=[f"PC{i+1}" for i in range(len(eigvals))])
    loadings = pd.DataFrame(
        eigvecs,
        index=cov.columns,
        columns=[f"PC{i+1}" for i in range(len(eigvals))],
    )
    return explained, loadings


def ols(y: np.ndarray, x: np.ndarray) -> dict[str, np.ndarray | float]:
    """Least squares with an intercept column added automatically."""
    y = np.asarray(y, dtype=float).reshape(-1)
    x = np.asarray(x, dtype=float)
    if x.ndim == 1:
        x = x.reshape(-1, 1)
    design = np.column_stack([np.ones(len(y)), x])
    beta, *_ = np.linalg.lstsq(design, y, rcond=None)
    fitted = design @ beta
    resid = y - fitted
    ss_res = float(resid @ resid)
    ss_tot = float(((y - y.mean()) ** 2).sum())
    r2 = 1.0 - ss_res / ss_tot if ss_tot else np.nan
    return {"beta": beta, "fitted": fitted, "resid": resid, "r2": r2}
