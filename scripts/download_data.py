#!/usr/bin/env python3
"""Download public market data used by the notebooks and cache it locally."""

from __future__ import annotations

import io
import zipfile
from datetime import UTC, datetime

import pandas as pd
import requests
import yfinance as yf

from quant_math.paths import DATA_PROCESSED, DATA_RAW
from quant_math.universe import (
    ETF_UNIVERSE,
    FRED_SERIES,
    SECTOR_ETFS,
    SINGLE_NAMES,
    START,
)

FRENCH_BASE = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp"
FRED_CSV = "https://fred.stlouisfed.org/graph/fredgraph.csv"


def _save(frame: pd.DataFrame, stem: str) -> None:
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    frame = frame.sort_index()
    frame.index.name = "date"
    parquet = DATA_PROCESSED / f"{stem}.parquet"
    csv = DATA_PROCESSED / f"{stem}.csv"
    frame.to_parquet(parquet)
    frame.to_csv(csv)
    print(f"  wrote {parquet.name}  shape={frame.shape}")


def download_yahoo(tickers: list[str], stem: str) -> pd.DataFrame:
    print(f"Yahoo Finance: {stem} ({len(tickers)} tickers)")
    raw = yf.download(
        tickers=tickers,
        start=START,
        auto_adjust=True,
        progress=False,
        threads=True,
        group_by="column",
    )
    if raw.empty:
        raise RuntimeError(f"yfinance returned no rows for {stem}")

    if isinstance(raw.columns, pd.MultiIndex):
        prices = raw["Close"].copy()
    else:
        prices = raw[["Close"]].copy()
        prices.columns = tickers

    prices = prices.dropna(how="all").sort_index()
    prices.index = pd.to_datetime(prices.index).tz_localize(None)
    missing = [t for t in tickers if t not in prices.columns or prices[t].dropna().empty]
    if missing:
        print(f"  warning: missing tickers {missing}")
    prices = prices.dropna(axis=1, how="all")
    raw_path = DATA_RAW / f"{stem}.csv"
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    prices.to_csv(raw_path)
    _save(prices, stem)
    return prices


def _french_csv_from_zip(url: str, cache_name: str) -> str:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    cache = DATA_RAW / cache_name
    print(f"Ken French: {url}")
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    cache.write_bytes(response.content)
    with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
        name = zf.namelist()[0]
        return zf.read(name).decode("latin-1")


def _parse_french_daily(text: str) -> pd.DataFrame:
    lines = text.splitlines()
    start = None
    for i, line in enumerate(lines):
        if line.strip()[:8].isdigit() and "," in line:
            start = i
            break
        if line.lower().startswith(",mkt") or line.lower().startswith("mkt"):
            start = i + 1
            header = line
            break
    if start is None:
        raise RuntimeError("Could not find French data table")

    header_idx = start - 1
    while header_idx >= 0 and not lines[header_idx].strip():
        header_idx -= 1
    header = [h.strip() for h in lines[header_idx].split(",")]
    if header[0] == "":
        header[0] = "date"

    rows = []
    for line in lines[start:]:
        if not line.strip():
            break
        parts = [p.strip() for p in line.split(",")]
        if not parts[0].isdigit():
            break
        rows.append(parts)

    frame = pd.DataFrame(rows, columns=header[: len(rows[0])])
    frame["date"] = pd.to_datetime(frame["date"], format="%Y%m%d")
    frame = frame.set_index("date")
    for col in frame.columns:
        frame[col] = pd.to_numeric(frame[col], errors="coerce") / 100.0
    return frame.dropna(how="all")


def download_french() -> pd.DataFrame:
    ff5 = _parse_french_daily(
        _french_csv_from_zip(
            f"{FRENCH_BASE}/F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",
            "F-F_Research_Data_5_Factors_2x3_daily_CSV.zip",
        )
    )
    mom = _parse_french_daily(
        _french_csv_from_zip(
            f"{FRENCH_BASE}/F-F_Momentum_Factor_daily_CSV.zip",
            "F-F_Momentum_Factor_daily_CSV.zip",
        )
    )
    mom = mom.rename(columns={mom.columns[0]: "Mom"})
    factors = ff5.join(mom[["Mom"]], how="left")
    factors = factors.loc[START:]
    _save(factors, "ff_factors_daily")
    return factors


def download_fred() -> pd.DataFrame:
    print("FRED: rates, curve, VIX, credit")
    series = []
    for sid in FRED_SERIES:
        url = f"{FRED_CSV}?id={sid}"
        frame = pd.read_csv(url, parse_dates=["observation_date"])
        frame = frame.rename(columns={"observation_date": "date", sid: sid})
        frame = frame.set_index("date")
        frame[sid] = pd.to_numeric(frame[sid], errors="coerce")
        series.append(frame[[sid]])
        print(f"  {sid}: {frame[sid].dropna().shape[0]} observations")
    out = pd.concat(series, axis=1, sort=True).sort_index().loc[START:]
    raw_path = DATA_RAW / "fred_daily.csv"
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    out.to_csv(raw_path)
    _save(out, "fred_daily")
    return out


def write_manifest(tables: dict[str, pd.DataFrame]) -> None:
    stamp = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    lines = [
        "# Processed data snapshot",
        "",
        f"Downloaded: {stamp}",
        f"Start date requested: {START}",
        "",
        "| Table | Rows | Columns | First | Last |",
        "|-------|------|---------|-------|------|",
    ]
    for name, frame in tables.items():
        first = frame.index.min().date()
        last = frame.index.max().date()
        lines.append(
            f"| `{name}` | {len(frame)} | {frame.shape[1]} | {first} | {last} |"
        )
    lines += [
        "",
        "Refresh with `python scripts/download_data.py`.",
        "Raw downloads live in `data/raw/` and are gitignored.",
        "",
    ]
    (DATA_PROCESSED / "README.md").write_text("\n".join(lines))


def main() -> None:
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)

    etf = download_yahoo(list(ETF_UNIVERSE), "etf_prices")
    sector = download_yahoo(list(SECTOR_ETFS), "sector_prices")
    equity = download_yahoo(list(SINGLE_NAMES) + ["SPY"], "equity_prices")
    all_prices = etf.join(sector, how="outer").join(
        equity.drop(columns=["SPY"], errors="ignore"), how="outer"
    )
    _save(all_prices, "all_prices")
    factors = download_french()
    fred = download_fred()
    write_manifest(
        {
            "etf_prices": etf,
            "sector_prices": sector,
            "equity_prices": equity,
            "all_prices": all_prices,
            "ff_factors_daily": factors,
            "fred_daily": fred,
        }
    )
    print("done")


if __name__ == "__main__":
    main()
