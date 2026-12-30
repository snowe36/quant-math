"""Price-to-return transforms used throughout the notebooks."""

from __future__ import annotations

import numpy as np
import pandas as pd


def simple_returns(prices: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    return prices.pct_change().dropna(how="all")


def log_returns(prices: pd.DataFrame | pd.Series) -> pd.DataFrame | pd.Series:
    return np.log(prices).diff().dropna(how="all")


def annualize_mean(daily: pd.Series | pd.DataFrame, periods: int = 252):
    return daily.mean() * periods


def annualize_vol(daily: pd.Series | pd.DataFrame, periods: int = 252):
    return daily.std() * np.sqrt(periods)
