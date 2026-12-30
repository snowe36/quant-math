#!/usr/bin/env python3
"""Hero figures for the README, drawn from the same cached data as the notebooks."""

from __future__ import annotations

import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns

from quant_math.data import load_factors, load_prices, load_returns
from quant_math.linalg import ols, pca_from_covariance, sample_covariance
from quant_math.paths import FIGURES
from quant_math.returns import log_returns, simple_returns
from quant_math.style import PALETTE, apply_style


def save(fig: plt.Figure, name: str) -> None:
    FIGURES.mkdir(parents=True, exist_ok=True)
    path = FIGURES / name
    fig.savefig(path)
    plt.close(fig)
    print(f"wrote {path}")


def fig_growth() -> None:
    prices = load_prices("etf")[["SPY", "TLT", "GLD", "HYG"]]
    norm = prices / prices.iloc[0] * 100
    fig, ax = plt.subplots(figsize=(9.2, 4.4))
    for col in norm.columns:
        ax.plot(norm.index, norm[col], label=col)
    ax.set_title("Growth of 100 since 2015")
    ax.set_ylabel("Index, start = 100")
    ax.legend(ncol=4)
    save(fig, "fig1_growth_of_100.png")


def fig_two_asset() -> None:
    rets = load_returns("etf", how="simple")[["SPY", "TLT"]].dropna()
    mu = rets.mean() * 252
    cov = rets.cov() * 252
    weights = np.linspace(0, 1, 101)
    vols, means = [], []
    for w_spy in weights:
        w = np.array([w_spy, 1 - w_spy])
        means.append(float(w @ mu.to_numpy()))
        vols.append(float(np.sqrt(w @ cov.to_numpy() @ w)))
    fig, ax = plt.subplots(figsize=(6.6, 5.0))
    sc = ax.scatter(vols, means, c=weights, cmap="viridis", s=18)
    ax.scatter(np.sqrt(cov.loc["TLT", "TLT"]), mu["TLT"], color=PALETTE["coral"], s=55, zorder=3)
    ax.scatter(np.sqrt(cov.loc["SPY", "SPY"]), mu["SPY"], color=PALETTE["teal"], s=55, zorder=3)
    ax.set_xlabel("Annualized volatility")
    ax.set_ylabel("Annualized mean return")
    ax.set_title("SPY–TLT portfolios as a weight moves from 0 to 1")
    fig.colorbar(sc, ax=ax, label="Weight in SPY")
    save(fig, "fig2_two_asset_curve.png")


def fig_pca() -> None:
    rets = log_returns(load_prices("sector")).dropna()
    corr = rets.corr()
    fig, ax = plt.subplots(figsize=(7.6, 6.2))
    sns.heatmap(corr, ax=ax, cmap="vlag", vmin=0.2, vmax=1.0, square=True, cbar_kws={"shrink": 0.8})
    ax.set_title("Sector ETF correlations")
    save(fig, "fig3_sector_correlations.png")

    explained, _loadings = pca_from_covariance(sample_covariance(rets))
    fig, ax = plt.subplots(figsize=(7.2, 4.0))
    ax.bar(explained.index, explained.values, color=PALETTE["teal"])
    ax.plot(explained.index, explained.cumsum(), color=PALETTE["coral"], marker="o")
    ax.set_ylim(0, 1.05)
    ax.set_ylabel("Share of variance")
    ax.set_title("Sector PCA scree plot")
    save(fig, "fig4_sector_pca_scree.png")


def fig_capm() -> None:
    prices = load_prices("equity")
    stock_rets = simple_returns(prices)
    factors = load_factors()
    data = stock_rets.join(factors, how="inner").dropna()
    y = (data["AAPL"] - data["RF"]).to_numpy()
    x = data["Mkt-RF"].to_numpy()
    fit = ols(y, x)
    alpha, beta = fit["beta"]
    fig, ax = plt.subplots(figsize=(6.0, 5.2))
    ax.scatter(x, y, s=8, alpha=0.3, color=PALETTE["blue"])
    grid = np.linspace(x.min(), x.max(), 50)
    ax.plot(grid, alpha + beta * grid, color=PALETTE["coral"], lw=2)
    ax.set_xlabel("Market excess return")
    ax.set_ylabel("AAPL excess return")
    ax.set_title(f"CAPM projection for AAPL   β = {beta:.2f}")
    save(fig, "fig5_aapl_capm.png")


def main() -> None:
    apply_style()
    fig_growth()
    fig_two_asset()
    fig_pca()
    fig_capm()


if __name__ == "__main__":
    main()
