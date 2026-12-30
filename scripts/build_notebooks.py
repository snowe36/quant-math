#!/usr/bin/env python3
"""Write the curriculum notebooks from source cells."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf

ROOT = Path(__file__).resolve().parents[1]
NB_DIR = ROOT / "notebooks"


def md(source: str) -> nbf.NotebookNode:
    return nbf.v4.new_markdown_cell(source.strip() + "\n")


def code(source: str) -> nbf.NotebookNode:
    return nbf.v4.new_code_cell(source.strip() + "\n")


def write(name: str, cells: list) -> None:
    nb = nbf.v4.new_notebook()
    nb["cells"] = cells
    nb["metadata"] = {
        "kernelspec": {
            "display_name": "Python 3",
            "language": "python",
            "name": "python3",
        },
        "language_info": {"name": "python", "pygments_lexer": "ipython3"},
    }
    path = NB_DIR / name
    nbf.write(nb, path)
    print(f"wrote {path.relative_to(ROOT)}")


SETUP = """
from pathlib import Path
import sys

ROOT = Path.cwd() if (Path.cwd() / "src").exists() else Path.cwd().parent
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from quant_math.style import PALETTE, apply_style
from quant_math.data import load_prices, load_returns, load_factors, load_fred
from quant_math.returns import log_returns, simple_returns

apply_style()
pd.set_option("display.float_format", lambda x: f"{x:0.4f}")
"""


def read_code(text: str):
    return md("### Read the code\n\n" + text.strip())


def drill(title: str, prompt: str, starter: str, checker: str) -> list:
    return [
        md(f"## {title}\n\n{prompt.strip()}\n\nWrite the function, run the cell, then run the checker. `[WAIT]` means the stub is still empty. `[FAIL]` tells you what to fix. `[PASS]` means the math is right."),
        code(starter),
        code(checker),
    ]


def notebook_00() -> list:
    return [
        md(
            """
# 00 · Setup and first plots

This notebook is the on-ramp. You will load real prices, turn them into returns, and make the first pictures that every later notebook reuses.

**Math you will use:** indexing, differences, logarithms.  
**Market object:** a price path \(S_t\) and its daily return.

Work pattern: read the markdown, run the worked cell, read **Read the code**, then do the drill at the bottom. How the checkers work is in [`docs/practice.md`](../docs/practice.md).
"""
        ),
        md("## 1. Load the toolkit"),
        code(SETUP),
        read_code(
            """
- `ROOT` finds the repo whether the kernel started in `notebooks/` or the project root.
- `sys.path` lets the notebook import `quant_math` from `src/` without a separate install step.
- `apply_style()` sets the paper background, navy titles, and the color cycle used in every figure.
- `load_prices` and `load_returns` read the cached parquet files in `data/processed/`.
"""
        ),
        md(
            """
## 2. Prices are a table indexed by date

Each column is an asset. Each row is a trading day. We use **adjusted closes**, so splits and dividends are already folded into the path.
"""
        ),
        code(
            """
prices = load_prices("etf")
print(prices.shape)
prices[["SPY", "TLT", "GLD", "HYG"]].tail()
"""
        ),
        read_code(
            """
- `load_prices("etf")` returns a DataFrame: rows are dates, columns are tickers.
- `.tail()` shows the last five rows so you can see the latest adjusted closes.
- Shape `(3015, 12)` means 3,015 trading days and 12 ETFs in this snapshot.
"""
        ),
        md(
            """
## 3. Normalize so assets can share one axis

A \$700 share and a \$80 share cannot be compared on raw price. Divide each series by its first value and multiply by 100: every path starts at 100, and the chart shows **growth of \$1**.
"""
        ),
        code(
            """
cols = ["SPY", "TLT", "GLD", "HYG"]
norm = prices[cols] / prices[cols].iloc[0] * 100

fig, ax = plt.subplots(figsize=(10, 4.8))
for col in cols:
    ax.plot(norm.index, norm[col], label=col)
ax.set_title("Growth of 100 since 2015")
ax.set_ylabel("Index, start = 100")
ax.legend(ncol=4)
plt.show()
"""
        ),
        read_code(
            """
- `prices[cols].iloc[0]` is the first row of those four columns: the starting prices.
- Dividing by that row puts every series on a common start of 1; multiplying by 100 makes it "growth of 100".
- The `for` loop draws one line per ticker on the same axes, which is the whole point of normalizing.
"""
        ),
        md(
            """
## 4. Log scale for long compounding

On a linear axis, a move from 100 to 200 looks the same size as a move from 400 to 500. On a log axis, equal **percentage** moves have equal height. Compounding is multiplicative, so the log axis is the honest one.
"""
        ),
        code(
            """
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharex=True)
axes[0].plot(norm.index, norm["SPY"], color=PALETTE["teal"])
axes[0].set_title("SPY, linear scale")
axes[1].plot(norm.index, norm["SPY"], color=PALETTE["teal"])
axes[1].set_yscale("log")
axes[1].set_title("SPY, log scale")
for ax in axes:
    ax.set_ylabel("Index")
plt.show()
"""
        ),
        md(
            """
## 5. From prices to returns

The **simple return** is the percent change:

\\[
R_t = \\frac{S_t - S_{t-1}}{S_{t-1}}
\\]

The **log return** is the difference of logs:

\\[
r_t = \\log S_t - \\log S_{t-1} = \\log(1 + R_t)
\\]

Log returns add across time. That is why continuous-time models prefer them.
"""
        ),
        code(
            """
spy = prices["SPY"]
simple = simple_returns(spy)
log = log_returns(spy)

compare = pd.DataFrame({"simple": simple, "log": log})
print(compare.head())
print("sum of log returns =", float(log.sum()))
print("log(S_T / S_0)     =", float(np.log(spy.iloc[-1] / spy.iloc[0])))
"""
        ),
        read_code(
            """
- `simple_returns` is `prices.pct_change()`: today's price over yesterday's, minus 1.
- `log_returns` is `np.log(prices).diff()`: the daily change on a log scale.
- The two printed totals match because log returns **add**. Simple returns do not; they compound.
"""
        ),
        code(
            """
fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
axes[0].plot(simple.index, simple, color=PALETTE["slate"], lw=0.6)
axes[0].set_title("SPY daily simple returns")
axes[0].set_ylabel("Return")

axes[1].hist(simple.dropna(), bins=80, color=PALETTE["teal"], alpha=0.9, density=True)
axes[1].axvline(0, color=PALETTE["navy"], lw=1)
axes[1].set_title("Most days are small; a few are not")
axes[1].set_xlabel("Daily simple return")
plt.show()
"""
        ),
        md(
            """
## 6. Rates and volatility live on a different clock

FRED gives yields and the VIX. Overlaying the 10-year yield on equity prices is a first look at the two main risk axes in this repo: **growth** and **discount rates**.
"""
        ),
        code(
            """
fred = load_fred()
fig, ax1 = plt.subplots(figsize=(10, 4.6))
ax1.plot(norm.index, norm["SPY"], color=PALETTE["teal"], label="SPY, start=100")
ax1.set_ylabel("SPY index")
ax2 = ax1.twinx()
ax2.plot(fred.index, fred["DGS10"], color=PALETTE["coral"], lw=1.3, label="10y yield")
ax2.set_ylabel("10-year yield, %")
ax2.spines["right"].set_visible(True)
ax1.set_title("Equity growth and the 10-year yield")
fig.legend(loc="upper left", bbox_to_anchor=(0.08, 0.88))
plt.show()
"""
        ),
        md(
            """
## Try it first

1. Rebuild the growth-of-100 chart with `QQQ` and `IWM`. Which one compounded faster after 2020?
2. Compute the annualized volatility of `TLT` and `SPY` with `returns.std() * sqrt(252)`.
3. Confirm that simple and log returns are close on quiet days and farther apart on crash days.
"""
        ),
        *drill(
            "Code drill · log returns",
            "Write `my_log_returns(prices)` yourself. Do not call `quant_math.returns.log_returns`. Use `np.log` and a difference.",
            """
def my_log_returns(prices):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_log_returns
check_log_returns(my_log_returns)
""",
        ),
        md("Next: [01 · Linear algebra of portfolios](01_linear_algebra_portfolios.ipynb)"),
    ]


def notebook_01() -> list:
    return [
        md(
            """
# 01 · Linear algebra of portfolios

A portfolio is a **weight vector**. Return is an **inner product**. Risk is a **quadratic form**. If those three sentences become pictures, the rest of mean–variance finance is commentary.

**Math:** vectors, dot products, matrix-vector products, quadratic forms.  
**Market object:** a book of ETFs with weights that sum to 1.
"""
        ),
        code(SETUP + "\nfrom quant_math.linalg import portfolio_return, portfolio_variance, sample_covariance\n"),
        md(
            """
## 1. Weights and the inner product

Hold weights \(w = (w_1, \\ldots, w_n)\) and observe asset returns \(r = (r_1, \\ldots, r_n)\). The portfolio return is

\\[
R_p = w^\\top r = \\sum_i w_i r_i
\\]

That is just a dot product. NumPy writes it as `w @ r`.
"""
        ),
        code(
            """
w = np.array([0.60, 0.40])          # 60% SPY, 40% TLT
r = np.array([0.012, -0.004])       # one day's simple returns
print("portfolio return:", portfolio_return(w, r))
print("same thing with @:", float(w @ r))
"""
        ),
        read_code(
            """
- `w` is the weight vector: 60% of the book in SPY, 40% in TLT.
- `r` is that day's asset-return vector, in the same order as `w`.
- `w @ r` multiplies matching entries and adds them: `0.60*0.012 + 0.40*(-0.004)`.
- `portfolio_return` is a thin wrapper around that inner product so the notebooks and tests share one definition.
"""
        ),
        md(
            """
## 2. Two assets, one slider

Let \(w\) be the weight in SPY and \(1-w\) the weight in TLT. As \(w\) moves from 0 to 1, expected return and volatility trace a curve. Correlation decides whether that curve bows left — the diversification benefit.
"""
        ),
        code(
            """
rets = load_returns("etf", how="simple")[["SPY", "TLT"]].dropna()
mu = rets.mean() * 252
cov = rets.cov() * 252
print("annualized mean\\n", mu)
print("annualized cov\\n", cov)
print("correlation", float(rets.corr().loc["SPY", "TLT"]))
"""
        ),
        code(
            """
weights = np.linspace(0, 1, 101)
rows = []
for w_spy in weights:
    w = np.array([w_spy, 1 - w_spy])
    rows.append(
        {
            "w_spy": w_spy,
            "mean": portfolio_return(w, mu.to_numpy()),
            "vol": np.sqrt(portfolio_variance(w, cov.to_numpy())),
        }
    )
curve = pd.DataFrame(rows)

fig, ax = plt.subplots(figsize=(7.2, 5.2))
sc = ax.scatter(curve["vol"], curve["mean"], c=curve["w_spy"], cmap="viridis", s=18)
ax.scatter(np.sqrt(cov.loc["TLT", "TLT"]), mu["TLT"], color=PALETTE["coral"], s=60, zorder=3, label="100% TLT")
ax.scatter(np.sqrt(cov.loc["SPY", "SPY"]), mu["SPY"], color=PALETTE["teal"], s=60, zorder=3, label="100% SPY")
sixty = curve.iloc[(curve["w_spy"] - 0.6).abs().argmin()]
ax.scatter(sixty["vol"], sixty["mean"], color=PALETTE["navy"], s=70, zorder=3, label="60/40")
ax.set_xlabel("Annualized volatility")
ax.set_ylabel("Annualized mean return")
ax.set_title("Two-asset portfolios: SPY vs TLT")
ax.legend()
fig.colorbar(sc, ax=ax, label="Weight in SPY")
plt.show()
"""
        ),
        md(
            """
The leftmost point is not 100% bonds. Mixing a little equity with bonds can **lower** volatility when the two assets are imperfectly correlated. That leftward bulge is the inner product of the off-diagonal covariance doing useful work.
"""
        ),
        md(
            """
## 3. Variance is a quadratic form

\\[
\\sigma_p^2 = w^\\top \\Sigma w
\\]

`sample_covariance` builds \(\\Sigma\) from the definition: center the return matrix \(X\), then form \(X^\\top X / (n-1)\). That is a Gram matrix. PCA in the next notebook starts from the same object.
"""
        ),
        code(
            """
panel = load_returns("etf", how="simple")[["SPY", "QQQ", "IWM", "TLT", "GLD"]].dropna()
sigma = sample_covariance(panel)
pd.testing.assert_frame_equal(sigma, panel.cov(), check_exact=False, rtol=1e-10)
sigma.round(6)
"""
        ),
        code(
            """
equal = np.repeat(1 / panel.shape[1], panel.shape[1])
print("equal-weight daily variance:", portfolio_variance(equal, sigma.to_numpy()))
print("equal-weight daily vol:     ", np.sqrt(portfolio_variance(equal, sigma.to_numpy())))
print("annualized vol:             ", np.sqrt(portfolio_variance(equal, sigma.to_numpy()) * 252))
"""
        ),
        md(
            """
## 4. Many assets, one matrix multiply

If \(R\) is a \(T \\times N\) return matrix and \(w\) is an \(N\)-vector, the whole history of portfolio returns is

\\[
r_p = R w
\\]

one matrix-vector product. No Python loop over days.
"""
        ),
        code(
            """
R = panel.to_numpy()
rp = R @ equal
port = pd.Series(rp, index=panel.index, name="equal_weight")

fig, ax = plt.subplots(figsize=(10, 4.4))
(1 + panel).cumprod().plot(ax=ax, lw=1.0, alpha=0.7)
(1 + port).cumprod().plot(ax=ax, color=PALETTE["navy"], lw=2.2, label="equal weight")
ax.set_title("Five ETFs and their equal-weight portfolio")
ax.set_ylabel("Growth of $1")
ax.legend(ncol=3)
plt.show()
"""
        ),
        md(
            """
## 5. Risk contributions

The gradient of volatility with respect to weights tells you whose risk you are actually holding:

\\[
\\frac{\\partial \\sigma_p}{\\partial w} = \\frac{\\Sigma w}{\\sigma_p}
\\]

Component risk \(w_i (\\Sigma w)_i / \\sigma_p\) sums to total volatility. Equal dollars are not equal risk.
"""
        ),
        code(
            """
sig_p = np.sqrt(portfolio_variance(equal, sigma.to_numpy()))
mcr = (sigma.to_numpy() @ equal) / sig_p
crc = equal * mcr
contrib = pd.Series(crc, index=panel.columns, name="vol contribution")

fig, ax = plt.subplots(figsize=(7.2, 4.2))
ax.bar(contrib.index, contrib.values, color=PALETTE["teal"])
ax.set_title("Equal weights, unequal volatility contributions")
ax.set_ylabel("Contribution to daily vol")
plt.show()
contrib
"""
        ),
        md(
            """
## Try it first

1. Replace equal weights with `60% SPY / 40% TLT` inside the five-asset panel (zeros elsewhere) and recompute risk contributions.
2. Show that \(\\sigma_p^2 = w^\\top \\Sigma w\) equals `np.var(R @ w, ddof=1)` for the equal-weight book.
3. Plot the two-asset curve again after setting the SPY–TLT covariance to zero. What happens to the bulge?
"""
        ),
        *drill(
            "Code drill · portfolio return",
            "Write the inner product yourself. `weights` and `asset_returns` are 1d arrays of the same length.",
            """
def my_portfolio_return(weights, asset_returns):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_portfolio_return
check_portfolio_return(my_portfolio_return)
""",
        ),
        *drill(
            "Code drill · portfolio variance",
            "Write \(w^\\top \\Sigma w\). In NumPy that is `w @ cov @ w`.",
            """
def my_portfolio_variance(weights, cov):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_portfolio_variance
check_portfolio_variance(my_portfolio_variance)
""",
        ),
        md("Next: [02 · Covariance and PCA](02_covariance_and_pca.ipynb)"),
    ]


def notebook_02() -> list:
    return [
        md(
            """
# 02 · Covariance and PCA

Sector returns move together. PCA asks: **which directions in asset space carry the variance?** The first principal component of equity sectors is almost always "the market." Later components are rotations — energy vs utilities, cyclicals vs defensives.

**Math:** covariance matrices, eigenvalues, orthonormal loadings.  
**Market object:** sector SPDR daily returns.
"""
        ),
        code(
            SETUP
            + "\nfrom quant_math.linalg import pca_from_covariance, sample_covariance\n"
            + "import seaborn as sns\n"
        ),
        md(
            """
## 1. A complete sector panel

`XLC` (communications) and `XLRE` (real estate) list later than the original nine SPDRs. Drop rows until every sector is present, otherwise the covariance matrix is estimated on different calendars.
"""
        ),
        code(
            """
prices = load_prices("sector")
rets = log_returns(prices).dropna()
print(rets.shape, rets.index.min().date(), "→", rets.index.max().date())
rets.tail()
"""
        ),
        md("## 2. Correlation is covariance after scaling"),
        code(
            """
corr = rets.corr()
fig, ax = plt.subplots(figsize=(8.2, 6.6))
sns.heatmap(
    corr,
    ax=ax,
    cmap="vlag",
    vmin=0.2,
    vmax=1.0,
    annot=True,
    fmt=".2f",
    annot_kws={"size": 8},
    square=True,
    cbar_kws={"shrink": 0.8},
)
ax.set_title("Sector ETF log-return correlations")
plt.show()
"""
        ),
        md(
            """
Every pair is positively correlated. Equity sectors share a common shock. PCA will pull that shock out as PC1.
"""
        ),
        md(
            """
## 3. Eigenvectors of the covariance matrix

If \(\\Sigma v = \\lambda v\), then \(v\) is a portfolio (not necessarily summing to 1) whose variance is \(\\lambda\). The largest \(\\lambda\) is the loudest common move.
"""
        ),
        code(
            """
cov = sample_covariance(rets)
explained, loadings = pca_from_covariance(cov)
print(explained.round(3))
print("cumulative:", explained.cumsum().round(3).to_dict())
"""
        ),
        read_code(
            """
- `sample_covariance` centers the return matrix and forms \(X^\\top X / (n-1)\). That matrix is \(\\Sigma\).
- `pca_from_covariance` calls `np.linalg.eigh`, which returns eigenvalues of a symmetric matrix from small to large; the code then reverses them.
- `explained` is each eigenvalue divided by the sum: the share of variance in that direction.
- `loadings` are the eigenvectors. Column `PC1` is the loudest common move.
"""
        ),
        code(
            """
fig, ax = plt.subplots(figsize=(7.4, 4.2))
ax.bar(explained.index, explained.values, color=PALETTE["teal"])
ax.plot(explained.index, explained.cumsum(), color=PALETTE["coral"], marker="o")
ax.set_ylabel("Share of variance")
ax.set_title("Scree plot: sector covariance eigenvalues")
ax.set_ylim(0, 1.05)
plt.show()
"""
        ),
        md(
            """
## 4. Read the loadings

PC1 loadings with the **same sign** mean "everything up / everything down." PC2 loadings that split energy and materials from staples and utilities are a cyclical–defensive rotation.
"""
        ),
        code(
            """
fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), sharey=True)
for ax, pc, color in zip(axes, ["PC1", "PC2"], [PALETTE["teal"], PALETTE["coral"]]):
    vals = loadings[pc].sort_values()
    ax.barh(vals.index, vals.values, color=color)
    ax.axvline(0, color=PALETTE["navy"], lw=1)
    ax.set_title(f"{pc} loadings")
plt.show()
loadings[["PC1", "PC2"]].round(3)
"""
        ),
        md(
            """
## 5. Project the history onto the first two components

The score on day \(t\) is \(z_t = V^\\top (r_t - \\bar r)\). Plotting cumulative PC1 is a cleaned-up market index built only from sector returns.
"""
        ),
        code(
            """
x = rets - rets.mean()
scores = x.to_numpy() @ loadings[["PC1", "PC2"]].to_numpy()
scores = pd.DataFrame(scores, index=rets.index, columns=["PC1", "PC2"])

fig, axes = plt.subplots(2, 1, figsize=(10, 6.2), sharex=True)
axes[0].plot(scores.index, scores["PC1"].cumsum(), color=PALETTE["teal"])
axes[0].set_title("Cumulative PC1: the shared equity shock")
axes[1].plot(scores.index, scores["PC2"].cumsum(), color=PALETTE["coral"])
axes[1].set_title("Cumulative PC2: the rotation")
plt.show()
"""
        ),
        code(
            """
spy = load_returns("etf")["SPY"].reindex(rets.index)
aligned = pd.concat([scores["PC1"], spy], axis=1).dropna()
# PC1 sign is arbitrary; flip so it correlates positively with SPY
if aligned.corr().iloc[0, 1] < 0:
    aligned["PC1"] *= -1
print("corr(PC1, SPY) =", float(aligned.corr().iloc[0, 1]))

fig, ax = plt.subplots(figsize=(5.4, 5.2))
ax.scatter(aligned["SPY"], aligned["PC1"], s=8, alpha=0.35, color=PALETTE["blue"])
ax.set_xlabel("SPY log return")
ax.set_ylabel("PC1 score")
ax.set_title("PC1 vs the market ETF")
plt.show()
"""
        ),
        md(
            """
## Try it first

1. Repeat PCA on the multi-asset ETF panel (`SPY`, `TLT`, `GLD`, `HYG`, `EEM`, `DBC`). Does PC1 still look like "risk-on"?
2. Standardize each sector to unit variance **before** PCA (correlation PCA). Do the loadings change much?
3. How many components do you need to reach 80% of sector variance?
"""
        ),
        *drill(
            "Code drill · covariance from the definition",
            "Write `my_sample_covariance(returns)` for a DataFrame of returns. Center the columns, then form \(X^\\top X / (n-1)\). Return a NumPy array.",
            """
def my_sample_covariance(returns):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
panel = load_returns("etf")[["SPY", "TLT", "GLD"]].dropna()
try:
    got = np.asarray(my_sample_covariance(panel), dtype=float)
    expected = panel.cov().to_numpy()
    if np.allclose(got, expected):
        print("[PASS] sample covariance matches pandas .cov()")
    else:
        print("[FAIL] center first, then X.T @ X / (n-1)")
except NotImplementedError:
    print("[WAIT] fill in YOUR CODE HERE, then re-run this cell.")
except Exception as exc:
    print(f"[FAIL] {type(exc).__name__}: {exc}")
""",
        ),
        md("Next: [03 · Least squares and factors](03_least_squares_and_factors.ipynb)"),
    ]


def notebook_03() -> list:
    return [
        md(
            """
# 03 · Least squares and factors

CAPM beta is a regression slope. Fama–French is the same geometry with more columns. Least squares is the projection of a return history onto the span of the factors.

**Math:** normal equations, projection, \(R^2\).  
**Market object:** single-name excess returns vs Ken French factors.
"""
        ),
        code(
            SETUP
            + "\nfrom quant_math.linalg import ols\n"
            + "import statsmodels.api as sm\n"
        ),
        md(
            """
## 1. Align a stock with the market factor

French factors are already in decimal returns. `Mkt-RF` is the market excess return; `RF` is the daily risk-free rate. A stock's excess return is \(R_i - R_f\).
"""
        ),
        code(
            """
prices = load_prices("equity")
stock_rets = simple_returns(prices)
factors = load_factors()
data = stock_rets.join(factors, how="inner").dropna()
print(data.shape, data.index.min().date(), "→", data.index.max().date())

for name in ["AAPL", "MSFT", "JPM", "XOM", "JNJ"]:
    data[f"{name}_ex"] = data[name] - data["RF"]
data[["AAPL_ex", "Mkt-RF", "SMB", "HML", "RF"]].tail()
"""
        ),
        md(
            """
## 2. OLS from scratch

With an intercept, the CAPM regression is

\\[
R_i - R_f = \\alpha + \\beta (R_m - R_f) + \\varepsilon
\\]

`ols` builds the design matrix, solves least squares, and reports \(R^2\).
"""
        ),
        code(
            """
y = data["AAPL_ex"].to_numpy()
x = data["Mkt-RF"].to_numpy()
fit = ols(y, x)
alpha, beta = fit["beta"]
print(f"AAPL  alpha={alpha:.5f}  beta={beta:.3f}  R^2={fit['r2']:.3f}")

# check against statsmodels
sm_fit = sm.OLS(y, sm.add_constant(x)).fit()
print(sm_fit.params, "R^2", sm_fit.rsquared)
"""
        ),
        read_code(
            """
- `y` is AAPL's excess return: stock return minus the daily risk-free rate.
- `x` is the market excess return `Mkt-RF`.
- `ols` adds a column of ones, so `beta[0]` is alpha and `beta[1]` is the CAPM slope.
- The statsmodels fit is a check, not a different model. If the two disagree, the design matrix is wrong.
"""
        ),
        code(
            """
fig, ax = plt.subplots(figsize=(6.2, 5.4))
ax.scatter(data["Mkt-RF"], data["AAPL_ex"], s=8, alpha=0.3, color=PALETTE["blue"])
grid = np.linspace(data["Mkt-RF"].min(), data["Mkt-RF"].max(), 50)
ax.plot(grid, alpha + beta * grid, color=PALETTE["coral"], lw=2)
ax.axhline(0, color=PALETTE["grid"], lw=1)
ax.axvline(0, color=PALETTE["grid"], lw=1)
ax.set_xlabel("Market excess return")
ax.set_ylabel("AAPL excess return")
ax.set_title(f"CAPM fit for AAPL   β = {beta:.2f}")
plt.show()
"""
        ),
        md(
            """
## 3. Betas across names

A utility-like name should print a lower beta than a bank or a mega-cap tech stock. Estimate the same regression in a loop — still just linear algebra.
"""
        ),
        code(
            """
rows = []
for name in ["AAPL", "MSFT", "JPM", "XOM", "JNJ"]:
    fit_i = ols(data[f"{name}_ex"].to_numpy(), data["Mkt-RF"].to_numpy())
    rows.append({"name": name, "alpha": fit_i["beta"][0], "beta": fit_i["beta"][1], "r2": fit_i["r2"]})
capm = pd.DataFrame(rows).set_index("name")

fig, ax = plt.subplots(figsize=(6.8, 4.0))
ax.bar(capm.index, capm["beta"], color=PALETTE["teal"])
ax.axhline(1.0, color=PALETTE["coral"], ls="--", lw=1.2, label="market beta = 1")
ax.set_ylabel("CAPM beta")
ax.set_title("Market beta by name")
ax.legend()
plt.show()
capm.round(3)
"""
        ),
        md(
            """
## 4. Add size and value

The three-factor model projects onto `[Mkt-RF, SMB, HML]`. \(R^2\) usually rises, and the leftover alpha often shrinks. The code path does not change: more columns in \(X\).
"""
        ),
        code(
            """
rows = []
X3 = data[["Mkt-RF", "SMB", "HML"]].to_numpy()
for name in ["AAPL", "MSFT", "JPM", "XOM", "JNJ"]:
    y_i = data[f"{name}_ex"].to_numpy()
    capm_i = ols(y_i, data["Mkt-RF"].to_numpy())
    ff_i = ols(y_i, X3)
    rows.append(
        {
            "name": name,
            "capm_r2": capm_i["r2"],
            "ff3_r2": ff_i["r2"],
            "mkt": ff_i["beta"][1],
            "smb": ff_i["beta"][2],
            "hml": ff_i["beta"][3],
        }
    )
ff3 = pd.DataFrame(rows).set_index("name")
ff3.round(3)
"""
        ),
        code(
            """
fig, ax = plt.subplots(figsize=(7.2, 4.2))
idx = np.arange(len(ff3))
ax.bar(idx - 0.18, ff3["capm_r2"], width=0.36, color=PALETTE["slate"], label="CAPM")
ax.bar(idx + 0.18, ff3["ff3_r2"], width=0.36, color=PALETTE["teal"], label="FF3")
ax.set_xticks(idx, ff3.index)
ax.set_ylabel("R²")
ax.set_ylim(0, 1)
ax.set_title("How much daily variance the factors span")
ax.legend()
plt.show()
"""
        ),
        md(
            """
## 5. Residuals should look like leftover noise

If the market factor is doing its job, CAPM residuals are less correlated with `Mkt-RF` than the raw excess return is. They are not required to be Gaussian.
"""
        ),
        code(
            """
resid = pd.Series(fit["resid"], index=data.index, name="resid")
fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
axes[0].plot(resid.index, resid, color=PALETTE["slate"], lw=0.6)
axes[0].set_title("AAPL CAPM residuals")
axes[1].hist(resid, bins=70, color=PALETTE["teal"], density=True)
axes[1].set_title("Residual histogram")
plt.show()
print("corr(residual, market) =", float(np.corrcoef(resid, data["Mkt-RF"])[0, 1]))
"""
        ),
        md(
            """
## Try it first

1. Estimate a rolling 126-day beta for `JPM`. When did it spike?
2. Add `Mom` as a fourth factor. Does `AAPL` load on momentum in this sample?
3. Show that the OLS residual is orthogonal to every column of the design matrix: `design.T @ resid ≈ 0`.
"""
        ),
        *drill(
            "Code drill · OLS slope",
            "Write `my_beta(y, x)` that returns the slope from a regression of `y` on `x` **with an intercept**. You may use `np.linalg.lstsq`.",
            """
def my_beta(y, x):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
y = data["AAPL_ex"].to_numpy()
x = data["Mkt-RF"].to_numpy()
try:
    got = float(my_beta(y, x))
    expected = float(ols(y, x)["beta"][1])
    if np.isclose(got, expected, rtol=1e-6):
        print(f"[PASS] AAPL beta ≈ {got:.3f}")
    else:
        print(f"[FAIL] expected slope {expected:.3f}, got {got:.3f}. Did you add an intercept column?")
except NotImplementedError:
    print("[WAIT] fill in YOUR CODE HERE, then re-run this cell.")
except Exception as exc:
    print(f"[FAIL] {type(exc).__name__}: {exc}")
""",
        ),
        md("Next: [04 · Random walks, a preview of processes](04_random_walks_preview.ipynb)"),
    ]


def notebook_04() -> list:
    return [
        md(
            """
# 04 · Random walks, a preview of processes

Linear algebra described a **cross-section** of assets on each day. Stochastic processes describe one asset **through time**. This notebook is a visual trailer for Track D: scaled random walks, the \(\\sqrt{\\Delta t}\) rule, and geometric Brownian motion.

**Math:** i.i.d. shocks, cumulative sums, quadratic variation (by picture).  
**Market object:** simulated paths next to SPY log returns.
"""
        ),
        code(SETUP),
        md(
            """
## 1. A random walk is a cumulative sum of shocks

\\[
W_n = \\varepsilon_1 + \\cdots + \\varepsilon_n, \\qquad \\varepsilon_i = \\pm 1
\\]

The path wanders. The typical distance from zero grows like \(\\sqrt{n}\), not like \(n\).
"""
        ),
        code(
            """
rng = np.random.default_rng(7)
n_steps = 252
n_paths = 40
shocks = rng.choice([-1.0, 1.0], size=(n_paths, n_steps))
walks = np.cumsum(shocks, axis=1)

fig, ax = plt.subplots(figsize=(10, 4.6))
ax.plot(walks.T, color=PALETTE["teal"], alpha=0.25, lw=1)
ax.plot(walks.mean(axis=0), color=PALETTE["navy"], lw=2.2, label="cross-path mean")
ax.set_title("Forty simple random walks")
ax.set_xlabel("Step")
ax.legend()
plt.show()
"""
        ),
        md(
            """
## 2. Scale space by \(\\sqrt{\\Delta t}\)

To approximate Brownian motion on \([0,1]\), take \(N\) steps of size \(\\Delta t = 1/N\) and shocks of size \(\\sqrt{\\Delta t}\). Variance of the endpoint stays \(O(1)\) as \(N\) grows. That scaling is the whole reason continuous-time finance looks different from ordinary calculus.
"""
        ),
        code(
            """
def brownian_paths(n_paths, n_steps, seed=1):
    rng = np.random.default_rng(seed)
    dt = 1.0 / n_steps
    shocks = rng.normal(0.0, np.sqrt(dt), size=(n_paths, n_steps))
    w = np.concatenate([np.zeros((n_paths, 1)), np.cumsum(shocks, axis=1)], axis=1)
    t = np.linspace(0, 1, n_steps + 1)
    return t, w

fig, axes = plt.subplots(1, 3, figsize=(12, 3.8), sharey=True)
for ax, n in zip(axes, [50, 250, 1000]):
    t, w = brownian_paths(25, n, seed=3)
    ax.plot(t, w.T, color=PALETTE["blue"], alpha=0.35, lw=1)
    ax.set_title(f"N = {n} steps")
    ax.set_xlabel("t")
axes[0].set_ylabel("W_t")
fig.suptitle("Random walks scaled toward Brownian motion", y=1.03)
plt.show()
"""
        ),
        md(
            """
## 3. Quadratic variation

For a smooth path, the sum of squared increments \(\\sum (\\Delta x)^2\) goes to 0 as the mesh shrinks. For Brownian motion it goes to \(T\). That single fact is why \((dW)^2 = dt\) in Ito calculus, and why the ordinary chain rule fails.
"""
        ),
        code(
            """
rows = []
for n in [50, 100, 250, 500, 1000, 2500]:
    t, w = brownian_paths(1, n, seed=11)
    qv = np.sum(np.diff(w[0]) ** 2)
    smooth = np.linspace(0, 1, n + 1)
    qv_smooth = np.sum(np.diff(smooth) ** 2)
    rows.append({"n": n, "qv_brownian": qv, "qv_smooth": qv_smooth})
qv = pd.DataFrame(rows)
print(qv)

fig, ax = plt.subplots(figsize=(7.0, 4.2))
ax.plot(qv["n"], qv["qv_brownian"], marker="o", color=PALETTE["coral"], label="Brownian path")
ax.plot(qv["n"], qv["qv_smooth"], marker="o", color=PALETTE["teal"], label="smooth line")
ax.axhline(1.0, color=PALETTE["navy"], ls="--", lw=1, label="T = 1")
ax.set_xscale("log")
ax.set_xlabel("Number of steps")
ax.set_ylabel("Sum of squared increments")
ax.set_title("Quadratic variation survives only for the rough path")
ax.legend()
plt.show()
"""
        ),
        md(
            """
## 4. Geometric Brownian motion

Prices stay positive if the **log** price is a Brownian motion with drift:

\\[
dS_t = \\mu S_t\\, dt + \\sigma S_t\\, dW_t
\\]

The exact step is

\\[
S_{t+\\Delta t} = S_t \\exp\\big((\\mu - \\tfrac12 \\sigma^2)\\Delta t + \\sigma \\sqrt{\\Delta t}\\, Z\\big)
\\]

The \(\\tfrac12 \\sigma^2\) correction is Ito's lemma showing up early.
"""
        ),
        code(
            """
def gbm_paths(s0, mu, sigma, n_paths, n_steps, t_end=1.0, seed=5):
    rng = np.random.default_rng(seed)
    dt = t_end / n_steps
    z = rng.normal(size=(n_paths, n_steps))
    increments = (mu - 0.5 * sigma**2) * dt + sigma * np.sqrt(dt) * z
    log_s = np.log(s0) + np.cumsum(increments, axis=1)
    s = np.concatenate([np.full((n_paths, 1), s0), np.exp(log_s)], axis=1)
    t = np.linspace(0, t_end, n_steps + 1)
    return t, s

spy = load_prices("etf")["SPY"]
spy_rets = log_returns(spy)
mu = float(spy_rets.mean() * 252)
sigma = float(spy_rets.std() * np.sqrt(252))
print(f"SPY sample mu={mu:.3f}  sigma={sigma:.3f}")

t, s = gbm_paths(float(spy.iloc[-1]), mu, sigma, n_paths=30, n_steps=252)
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.plot(t, s.T, color=PALETTE["teal"], alpha=0.3, lw=1)
ax.plot(t, s.mean(axis=0), color=PALETTE["navy"], lw=2.2, label="mean path")
ax.set_title("GBM paths calibrated to SPY's sample drift and vol")
ax.set_xlabel("Years ahead")
ax.set_ylabel("Price")
ax.legend()
plt.show()
"""
        ),
        md(
            """
## 5. Real returns are rougher than this cartoon

GBM has independent Gaussian increments. SPY has volatility clustering and fat tails. Later notebooks will keep the Ito machinery and loosen the cartoon.
"""
        ),
        code(
            """
fig, axes = plt.subplots(1, 2, figsize=(11, 4.0))
axes[0].hist(spy_rets, bins=80, density=True, color=PALETTE["teal"], alpha=0.9, label="SPY")
rng = np.random.default_rng(21)
sim = rng.normal(spy_rets.mean(), spy_rets.std(), size=len(spy_rets))
axes[0].hist(sim, bins=80, density=True, histtype="step", color=PALETTE["coral"], lw=1.6, label="Gaussian")
axes[0].set_title("SPY log returns vs a Gaussian with the same mean/vol")
axes[0].legend()

roll = spy_rets.rolling(21).std() * np.sqrt(252)
axes[1].plot(roll.index, roll, color=PALETTE["navy"], lw=1.2)
axes[1].set_title("21-day realized volatility: clustering, not constant σ")
axes[1].set_ylabel("Annualized vol")
plt.show()
"""
        ),
        md(
            """
## Keep these three pictures

1. Walks wander like \(\\sqrt{t}\).
2. Squared Brownian increments add up to time.
3. Positive prices want a log, and the log picks up \(-\\tfrac12\\sigma^2\).
"""
        ),
        *drill(
            "Code drill · quadratic variation",
            "Write `my_quadratic_variation(path)` as the sum of squared increments. This is the first stochastic-calculus exercise: a smooth path loses this sum as the mesh shrinks; Brownian motion does not.",
            """
def my_quadratic_variation(path):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_quadratic_variation
check_quadratic_variation(my_quadratic_variation)
""",
        ),
        md("Next: [05 · Brownian motion](05_brownian_motion.ipynb)"),
    ]


def notebook_05() -> list:
    return [
        md(
            """
# 05 · Brownian motion

Notebook 04 showed the pictures. This notebook makes the definition usable in code.

A standard Brownian motion \(W\) on \([0,T]\) is a continuous path with:

1. \(W_0 = 0\)
2. independent increments
3. \(W_t - W_s \\sim N(0, t-s)\)

**Why finance cares:** if log-price increments are independent and Gaussian, the price is a geometric Brownian motion. Everything in Ito calculus is built on \(W\).
"""
        ),
        code(SETUP + "\nfrom quant_math.stoch import brownian_paths, quadratic_variation\n"),
        md(
            """
## 1. Build the path from increments

On a grid \(t_i = i\\Delta t\), draw

\\[
\\Delta W_i \\sim N(0, \\Delta t)
\\]

and set \(W_{t_{i+1}} = W_{t_i} + \\Delta W_i\). The \(\\sqrt{\\Delta t}\) is already inside the normal draw: `rng.normal(0, sqrt(dt))`.
"""
        ),
        code(
            """
t, W = brownian_paths(n_paths=12, n_steps=500, t_end=1.0, seed=2)
print("t shape", t.shape, "W shape", W.shape)
print("starts at", W[:, 0])
print("endpoint mean/var", W[:, -1].mean(), W[:, -1].var())

fig, ax = plt.subplots(figsize=(10, 4.6))
ax.plot(t, W.T, lw=1.1, alpha=0.8)
ax.axhline(0, color=PALETTE["navy"], lw=1)
ax.set_title("Twelve Brownian paths on [0, 1]")
ax.set_xlabel("t")
ax.set_ylabel("W_t")
plt.show()
"""
        ),
        read_code(
            """
- `n_steps=500` means \(\\Delta t = 1/500\).
- Each row of `W` is one path; each column is one time.
- `W[:, 0]` is the starting value, which must be 0.
- Across many paths, \(W_1\) should have mean 0 and variance 1, because \(W_1 \\sim N(0,1)\).
"""
        ),
        md(
            """
## 2. Independent increments

The move over \([0.2, 0.5]\) should not know about the move over \([0.5, 0.8]\). A scatter of those two increments should look like a blob, not a line.
"""
        ),
        code(
            """
_, paths = brownian_paths(n_paths=2500, n_steps=1000, seed=8)
i, j, k = 200, 500, 800
inc1 = paths[:, j] - paths[:, i]
inc2 = paths[:, k] - paths[:, j]
print("corr(increment 1, increment 2) =", float(np.corrcoef(inc1, inc2)[0, 1]))

fig, ax = plt.subplots(figsize=(5.4, 5.2))
ax.scatter(inc1, inc2, s=8, alpha=0.3, color=PALETTE["blue"])
ax.set_xlabel("W_0.5 - W_0.2")
ax.set_ylabel("W_0.8 - W_0.5")
ax.set_title("Non-overlapping increments are uncorrelated")
plt.show()
"""
        ),
        md(
            """
## 3. Quadratic variation is the clock

\\[
[W, W]_T = \\lim \\sum (W_{t_{i+1}} - W_{t_i})^2 = T
\\]

Ordinary calculus assumes this sum goes to 0. Brownian motion refuses. That is the fact Ito's lemma is built to handle.
"""
        ),
        code(
            """
rows = []
for n in [50, 100, 250, 500, 1000, 2500, 5000]:
    _, path = brownian_paths(1, n, seed=11)
    rows.append({"n": n, "qv": quadratic_variation(path[0])})
qv = pd.DataFrame(rows)
print(qv)

fig, ax = plt.subplots(figsize=(7.0, 4.2))
ax.plot(qv["n"], qv["qv"], marker="o", color=PALETTE["coral"])
ax.axhline(1.0, color=PALETTE["navy"], ls="--", label="T = 1")
ax.set_xscale("log")
ax.set_xlabel("steps")
ax.set_ylabel("sum of squared increments")
ax.set_title("Quadratic variation stays near 1")
ax.legend()
plt.show()
"""
        ),
        read_code(
            """
- `np.diff(path)` is the vector of increments \(\\Delta W_i\).
- Squaring and summing is the discrete quadratic variation.
- For a straight line from 0 to 1, that sum shrinks like \(1/n\). For Brownian motion it stays near 1.
"""
        ),
        *drill(
            "Code drill · quadratic variation",
            "Implement the sum of squared increments. The checker uses a toy path and a long Brownian path.",
            """
def my_quadratic_variation(path):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_quadratic_variation
check_quadratic_variation(my_quadratic_variation)
""",
        ),
        md("Next: [06 · The Ito integral](06_ito_integral.ipynb)"),
    ]


def notebook_06() -> list:
    return [
        md(
            """
# 06 · The Ito integral

An ordinary integral \(\\int f(t)\\,dt\) does not care whether you sample the left endpoint, the right endpoint, or the midpoint, once the mesh is fine. An integral against Brownian motion **does** care.

The **Ito integral** uses the left endpoint:

\\[
\\int_0^T H_t\\, dW_t \\approx \\sum_i H_{t_i} (W_{t_{i+1}} - W_{t_i})
\\]

That choice is the one that makes the integral a martingale, which is what pricing wants.
"""
        ),
        code(SETUP + "\nfrom quant_math.stoch import brownian_paths, ito_left_sum, ito_W_dW\n"),
        md(
            """
## 1. Left, right, and midpoint are different integrals

Take the integrand \(H_t = W_t\). Compute three Riemann sums on the same path.
"""
        ),
        code(
            """
_, W = brownian_paths(1, 4000, seed=5)
path = W[0]
dW = np.diff(path)
left = np.sum(path[:-1] * dW)
right = np.sum(path[1:] * dW)
mid = np.sum(0.5 * (path[:-1] + path[1:]) * dW)
print(f"left   {left:.4f}")
print(f"right  {right:.4f}")
print(f"mid    {mid:.4f}")
print(f"(W_T^2)/2           {(path[-1]**2)/2:.4f}")
print(f"(W_T^2 - T)/2       {(path[-1]**2 - 1)/2:.4f}")
"""
        ),
        read_code(
            """
- `path[:-1]` are the left endpoints; `path[1:]` are the right endpoints.
- `dW` is the matching increment vector.
- Left sum \(\\approx (W_T^2 - T)/2\). That extra \(-T/2\) is the Ito correction.
- Midpoint / right sums sit closer to the ordinary-calculus answer \(W_T^2 / 2\).
"""
        ),
        md(
            """
## 2. Watch the identity settle as the mesh shrinks

\\[
\\int_0^T W_t\\, dW_t = \\frac{W_T^2 - T}{2}
\\]
"""
        ),
        code(
            """
rows = []
for n in [50, 100, 250, 500, 1000, 2500, 5000]:
    _, W = brownian_paths(1, n, seed=5)
    path = W[0]
    rows.append(
        {
            "n": n,
            "ito": ito_W_dW(path),
            "identity": 0.5 * (path[-1] ** 2 - 1.0),
        }
    )
table = pd.DataFrame(rows)
table["gap"] = table["ito"] - table["identity"]
print(table)

fig, ax = plt.subplots(figsize=(7.0, 4.2))
ax.plot(table["n"], table["ito"], marker="o", color=PALETTE["teal"], label="left sum")
ax.plot(table["n"], table["identity"], marker="o", color=PALETTE["coral"], label="(W_T² - T)/2")
ax.set_xscale("log")
ax.set_xlabel("steps")
ax.set_title("Ito sum approaches the identity")
ax.legend()
plt.show()
"""
        ),
        md(
            """
## 3. Why left endpoints matter for a trading story

If \(H_t\) is a hedge, you must choose the position **before** the next Brownian shock. That is the left endpoint. Using the right endpoint is looking at the shock and then deciding the hedge.
"""
        ),
        *drill(
            "Code drill · Ito integral of W dW",
            "Write `my_ito_W_dW(path)` as the left-point sum \(\\sum W_{t_i}\\Delta W_i\). Do not use the closed form; the checker compares your sum with \((W_T^2 - T)/2\).",
            """
def my_ito_W_dW(path):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_ito_W_dW
check_ito_W_dW(my_ito_W_dW)
""",
        ),
        md("Next: [07 · Ito's lemma](07_ito_lemma.ipynb)"),
    ]


def notebook_07() -> list:
    return [
        md(
            """
# 07 · Ito's lemma

Ordinary chain rule: if \(x(t)\) is smooth, \(d(x^2) = 2x\\, dx\).

Brownian motion is not smooth. Ito's lemma keeps the second-order term:

\\[
d(W_t^2) = 2 W_t\\, dW_t + dt
\\]

The extra \(dt\) is exactly quadratic variation showing up in the chain rule.
"""
        ),
        code(SETUP + "\nfrom quant_math.stoch import brownian_paths, gbm_paths, ito_W_dW\n"),
        md(
            """
## 1. Check \(W^2\) on a simulated path

The discrete version of Ito's lemma is

\\[
W_{t_{i+1}}^2 - W_{t_i}^2 \\approx 2 W_{t_i} \\Delta W_i + (\\Delta W_i)^2
\\]

Summing the last term gives quadratic variation, which is about \(T\).
"""
        ),
        code(
            """
_, W = brownian_paths(1, 4000, seed=6)
path = W[0]
dW = np.diff(path)
ito_rhs = np.sum(2 * path[:-1] * dW + dW**2)
actual = path[-1] ** 2 - path[0] ** 2
print("actual W_T^2     ", actual)
print("Ito sum          ", ito_rhs)
print("ordinary 2∫W dW  ", 2 * ito_W_dW(path))
"""
        ),
        read_code(
            """
- `actual` is the true change in \(W^2\) from 0 to T.
- `ito_rhs` adds the second-order piece \((\\Delta W)^2\). It should match `actual`.
- `2 * ito_W_dW` is the ordinary chain rule. It misses by about \(T = 1\).
"""
        ),
        md(
            """
## 2. Geometric Brownian motion

A stock is modeled as

\\[
dS_t = \\mu S_t\\, dt + \\sigma S_t\\, dW_t
\\]

The exact solution stays positive. A coarse Euler step \(S + \\mu S\\Delta t + \\sigma S\\Delta W\) can cross zero. Apply Ito to \(f(S) = \\log S\):

\\[
d\\log S_t = \\big(\\mu - \\tfrac12 \\sigma^2\\big) dt + \\sigma\\, dW_t
\\]

So the exact simulation step is an exponential, not \(S + \\mu S\\Delta t + \\sigma S\\Delta W\).
"""
        ),
        code(
            """
s0, mu, sigma = 100.0, 0.08, 1.20
n_steps = 12  # coarse steps and high vol make Euler's negativity visible
t, good = gbm_paths(s0, mu, sigma, n_paths=40, n_steps=n_steps, seed=1)

# naive Euler step, which can go negative and misses the Ito correction
rng = np.random.default_rng(3)
dt = 1 / n_steps
bad = np.empty_like(good)
bad[:, 0] = s0
for i in range(n_steps):
    z = rng.normal(size=40)
    bad[:, i + 1] = bad[:, i] + mu * bad[:, i] * dt + sigma * bad[:, i] * np.sqrt(dt) * z

fig, axes = plt.subplots(1, 2, figsize=(11, 4.2), sharey=True)
axes[0].plot(t, good.T, color=PALETTE["teal"], alpha=0.35, lw=1)
axes[0].set_title("Exact GBM step, always positive")
axes[1].plot(t, bad.T, color=PALETTE["coral"], alpha=0.35, lw=1)
axes[1].axhline(0, color=PALETTE["navy"], lw=1)
axes[1].set_title("Coarse Euler steps can go negative")
for ax in axes:
    ax.set_xlabel("years")
axes[0].set_ylabel("S_t")
plt.show()
print("exact min", good.min(), "euler min", bad.min())
"""
        ),
        md(
            """
## 3. The mean of \(S_T\) is \(S_0 e^{\\mu T}\)

Because of the \(-\frac12\\sigma^2\) correction, \(\\mathbb{E}[S_T] = S_0 e^{\\mu T}\). If you forget the correction, the simulated mean drifts too high.
"""
        ),
        code(
            """
_, paths = gbm_paths(100.0, 0.08, 0.25, n_paths=8000, n_steps=1, t_end=1.0, seed=12)
print("sample mean S_T", paths[:, -1].mean())
print("S0 exp(mu T)   ", 100.0 * np.exp(0.08))
"""
        ),
        *drill(
            "Code drill · GBM terminals",
            "Write `my_gbm_terminal(s0, mu, sigma, tenor, n_paths, seed)` that returns an array of \(S_T\). Keep the \(-\frac12\\sigma^2\) correction. The checker looks at positivity and the mean.",
            """
def my_gbm_terminal(s0, mu, sigma, tenor, n_paths, seed):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_gbm_terminal
check_gbm_terminal(my_gbm_terminal)
""",
        ),
        md("Next: [08 · Black–Scholes](08_black_scholes.ipynb)"),
    ]


def notebook_08() -> list:
    return [
        md(
            """
# 08 · Black–Scholes

A European call pays \(\\max(S_T - K, 0)\). In the Black–Scholes model the stock is GBM, the short rate \(r\) is constant, and you can hedge continuously. The price is the discounted risk-neutral expectation

\\[
C = e^{-rT} \\mathbb{E}^{Q}[\\max(S_T - K, 0)]
\\]

and that expectation has a closed form. This notebook codes both the formula and the Monte Carlo.
"""
        ),
        code(
            SETUP
            + "\nfrom quant_math.stoch import bs_call, bs_put, mc_call\n"
            + "from scipy.stats import norm\n"
        ),
        md(
            """
## 1. The closed form

\\[
d_1 = \\frac{\\log(S/K) + (r + \\tfrac12\\sigma^2)T}{\\sigma\\sqrt{T}}, \\qquad d_2 = d_1 - \\sigma\\sqrt{T}
\\]

\\[
C = S N(d_1) - K e^{-rT} N(d_2)
\\]

\(N\) is the standard normal CDF. In SciPy that is `norm.cdf`.
"""
        ),
        code(
            """
spot, strike, tenor, rate, sigma = 100.0, 100.0, 1.0, 0.05, 0.20
call = bs_call(spot, strike, tenor, rate, sigma)
put = bs_put(spot, strike, tenor, rate, sigma)
print(f"call {call:.4f}")
print(f"put  {put:.4f}")
print("put-call parity gap", call - put - (spot - strike * np.exp(-rate * tenor)))
"""
        ),
        read_code(
            """
- `bs_call` builds \(d_1\) and \(d_2\), then mixes the stock and the discounted strike with normal probabilities.
- `bs_put` uses put-call parity: \(P = C - S + Ke^{-rT}\).
- The printed parity gap should be numerical dust, around \(10^{-12}\).
"""
        ),
        md(
            """
## 2. Price as a function of spot

Delta is the slope of this curve. Deep in the money the call tracks the stock; deep out of the money it is nearly worthless.
"""
        ),
        code(
            """
spots = np.linspace(40, 160, 121)
calls = [bs_call(s, 100.0, 1.0, 0.05, 0.20) for s in spots]
intrinsic = np.maximum(spots - 100.0, 0.0)

fig, ax = plt.subplots(figsize=(7.4, 4.6))
ax.plot(spots, calls, color=PALETTE["teal"], label="Black–Scholes call")
ax.plot(spots, intrinsic, color=PALETTE["coral"], ls="--", label="intrinsic max(S-K, 0)")
ax.set_xlabel("spot")
ax.set_ylabel("call price")
ax.set_title("Call value sits above intrinsic value")
ax.legend()
plt.show()
"""
        ),
        md(
            """
## 3. Monte Carlo is the same expectation, sampled

Under the pricing measure the drift is \(r\), not the historical \(\\mu\):

\\[
S_T = S_0 \\exp\\big((r - \\tfrac12\\sigma^2)T + \\sigma\\sqrt{T} Z\\big)
\\]

Average the payoff, then discount.
"""
        ),
        code(
            """
rows = []
for n in [500, 2000, 8000, 20000, 50000]:
    rows.append({"n_paths": n, "mc": mc_call(100, 100, 1.0, 0.05, 0.20, n_paths=n, seed=4)})
mc = pd.DataFrame(rows)
print(mc)
print("Black–Scholes", call)

fig, ax = plt.subplots(figsize=(7.0, 4.2))
ax.plot(mc["n_paths"], mc["mc"], marker="o", color=PALETTE["teal"], label="Monte Carlo")
ax.axhline(call, color=PALETTE["coral"], ls="--", label="closed form")
ax.set_xscale("log")
ax.set_xlabel("paths")
ax.set_ylabel("call price")
ax.set_title("Monte Carlo settles onto Black–Scholes")
ax.legend()
plt.show()
"""
        ),
        read_code(
            """
- `mc_call` draws one normal shock per path, builds \(S_T\), takes `maximum(S_T - K, 0)`, averages, and multiplies by \(e^{-rT}\).
- More paths shrink the Monte Carlo noise. They do not change the Black–Scholes assumptions.
- If your Monte Carlo is systematically high or low, check the drift: it must be `rate`, and it must include `- 0.5 * sigma**2`.
"""
        ),
        *drill(
            "Code drill · Black–Scholes call",
            "Write `my_bs_call(spot, strike, tenor, rate, sigma)` from the formula above. Use `scipy.stats.norm.cdf`.",
            """
from scipy.stats import norm

def my_bs_call(spot, strike, tenor, rate, sigma):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_bs_call
check_bs_call(my_bs_call)
""",
        ),
        *drill(
            "Code drill · Monte Carlo call",
            "Write `my_mc_call(...)`. Use the risk-neutral drift `rate`, keep the Ito correction, discount the average payoff.",
            """
def my_mc_call(spot, strike, tenor, rate, sigma, n_paths, seed):
    # YOUR CODE HERE
    raise NotImplementedError
""",
            """
from quant_math.checks import check_mc_call
check_mc_call(my_mc_call)
""",
        ),
        md(
            """
## Where this goes next

You now have the core loop of mathematical finance in code:

1. Linear algebra for portfolios and factors
2. Brownian motion and quadratic variation
3. Ito integrals and Ito's lemma
4. A hedged claim priced by Black–Scholes and by Monte Carlo

Later tracks can loosen the cartoon: stochastic volatility, jumps, and American exercise. The coding habit stays the same — write the function, run the checker, then explain the picture.

Back to the start: [00 · Setup](00_setup_and_first_plots.ipynb)
"""
        ),
    ]


def main() -> None:
    NB_DIR.mkdir(parents=True, exist_ok=True)
    write("00_setup_and_first_plots.ipynb", notebook_00())
    write("01_linear_algebra_portfolios.ipynb", notebook_01())
    write("02_covariance_and_pca.ipynb", notebook_02())
    write("03_least_squares_and_factors.ipynb", notebook_03())
    write("04_random_walks_preview.ipynb", notebook_04())
    write("05_brownian_motion.ipynb", notebook_05())
    write("06_ito_integral.ipynb", notebook_06())
    write("07_ito_lemma.ipynb", notebook_07())
    write("08_black_scholes.ipynb", notebook_08())


if __name__ == "__main__":
    main()
