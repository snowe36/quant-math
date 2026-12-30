"""Load cached market data written by scripts/download_data.py."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from quant_math.paths import DATA_PROCESSED
from quant_math.returns import log_returns, simple_returns


def _read_table(stem: str) -> pd.DataFrame:
    parquet = DATA_PROCESSED / f"{stem}.parquet"
    csv = DATA_PROCESSED / f"{stem}.csv"
    if parquet.exists():
        frame = pd.read_parquet(parquet)
    elif csv.exists():
        frame = pd.read_csv(csv, index_col=0, parse_dates=True)
    else:
        raise FileNotFoundError(
            f"Missing {stem} in {DATA_PROCESSED}. Run `python scripts/download_data.py` first."
        )
    frame.index = pd.to_datetime(frame.index)
    frame.index.name = "date"
    return frame.sort_index()


def load_prices(kind: str = "etf") -> pd.DataFrame:
    mapping = {
        "etf": "etf_prices",
        "sector": "sector_prices",
        "equity": "equity_prices",
        "all": "all_prices",
    }
    if kind not in mapping:
        raise ValueError(f"kind must be one of {sorted(mapping)}")
    return _read_table(mapping[kind])


def load_returns(kind: str = "etf", how: str = "log") -> pd.DataFrame:
    prices = load_prices(kind)
    if how == "log":
        return log_returns(prices).dropna()
    if how == "simple":
        return simple_returns(prices).dropna()
    raise ValueError("how must be 'log' or 'simple'")


def load_factors() -> pd.DataFrame:
    return _read_table("ff_factors_daily")


def load_fred() -> pd.DataFrame:
    return _read_table("fred_daily")


def processed_exists() -> bool:
    needed = [
        "etf_prices.parquet",
        "sector_prices.parquet",
        "equity_prices.parquet",
        "ff_factors_daily.parquet",
        "fred_daily.parquet",
    ]
    return all((DATA_PROCESSED / name).exists() for name in needed)


def snapshot_path(stem: str) -> Path:
    return DATA_PROCESSED / f"{stem}.parquet"
