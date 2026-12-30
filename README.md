# quant-math

**A learn-to-code path through mathematical finance, starting from portfolio linear algebra and walking toward stochastic calculus.**

Visual notebooks on public market data: prices become vectors, covariance becomes a Gram matrix, CAPM becomes a projection, and random walks become the reason Ito calculus is not ordinary calculus. This is a study repo, not a trading system and not a pricing library.

Repo: [github.com/snowe36/quant-math](https://github.com/snowe36/quant-math)

---

## The problem

Quant finance textbooks often jump from matrix notation to Brownian motion without making the objects visible. A covariance matrix stays a formula. A beta stays a regression printout. The harder learning question is:

**Can the same linear-algebra operations be coded from NumPy, checked on real returns, and drawn clearly enough that stochastic processes feel like the next step rather than a new subject?**

Naive charting of raw prices hides that. Adjusted closes, log returns, aligned calendars, and pictures of the actual operators are the curriculum.

## What this repo builds

1. **Download** Yahoo Finance ETFs and single names, Ken French daily factors, and FRED rates / VIX / credit
2. **Cache** processed tables so the notebooks run offline after the first pull
3. **Teach** portfolio weights, quadratic risk, PCA, and least-squares factor models in order
4. **Draw** the geometry: two-asset curves, sector heatmaps, scree plots, CAPM scatters, Brownian paths
5. **Continue** through Brownian motion, Ito integrals, Ito's lemma, and Black–Scholes
6. **Check** each coding drill with a PASS/FAIL cell, or with `python scripts/check_exercise.py`

<p align="center">
  <img src="reports/figures/fig2_two_asset_curve.png" alt="SPY-TLT portfolio mean-volatility curve as the equity weight moves from 0 to 1" width="720"/>
</p>

<p align="center"><em>Figure 2. As the SPY weight rises from 0 to 1, mean and volatility trace a curve. Sample correlation is −0.17, so the mix bulges left of the straight line between the two endpoints.</em></p>

## Key results

Snapshot downloaded 2026-12-30. Prices run 2015-01-02 → 2026-12-29 (3,015 sessions). French factors currently end 2026-10-30.

| Check | Result |
|-------|--------|
| SPY growth of 100 | **436.4** |
| TLT growth of 100 | **87.8** |
| SPY–TLT daily correlation | **−0.17** |
| Sector panel after `XLC` lists | **2,143** days × 11 SPDRs |
| PC1 share of sector variance | **64.3%** |
| Components to reach 80% sector variance | **3** |
| AAPL CAPM beta vs French market | **1.14** |
| AAPL CAPM \(R^2\) | **0.52** |

These numbers move when the cache is refreshed. They describe this sample; they are not forecasts.

## Quick start

Python 3.11+.

```bash
git clone https://github.com/snowe36/quant-math.git && cd quant-math
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
jupyter notebook notebooks/00_setup_and_first_plots.ipynb
```

Processed data are already in `data/processed/`. Refresh with `python scripts/download_data.py`.

To test a coding drill after you write it:

```bash
python scripts/check_exercise.py 06
```

Details: [`docs/practice.md`](docs/practice.md).

## Curriculum

Work the notebooks in order. Full track notes live in [`docs/curriculum.md`](docs/curriculum.md).

| Track | Status | Notebooks |
|-------|--------|-----------|
| A · Linear algebra | ready | `00`–`03` |
| D · Stochastic processes | ready | `04`–`05` |
| E · Stochastic calculus | ready | `06`–`08` |
| B · Probability and mean–variance | next | — |
| C · Time series | planned | — |

Tracks D and E are in the repo now because they were the stated destination. Tracks B and C still fill the probability and time-series gap.

<p align="center">
  <img src="reports/figures/fig4_sector_pca_scree.png" alt="Scree plot of sector ETF covariance eigenvalues" width="720"/>
</p>

<p align="center"><em>Figure 4. One eigenvalue dominates: PC1 carries 64% of sector variance. The market mode is a linear-algebra fact before it is a factor-model slogan.</em></p>

<p align="center">
  <img src="reports/figures/fig5_aapl_capm.png" alt="AAPL excess returns versus market excess returns with CAPM fit" width="640"/>
</p>

<p align="center"><em>Figure 5. CAPM beta is the slope of a projection. On this sample AAPL prints β = 1.14 and R² = 0.52 against the French market excess return.</em></p>

## Data

| Source | Tables | Role |
|--------|--------|------|
| Yahoo Finance | `etf_prices`, `sector_prices`, `equity_prices` | prices and returns |
| Ken French Data Library | `ff_factors_daily` | CAPM and Fama–French |
| FRED | `fred_daily` | yields, curve, VIX, credit |

Details: [`data/README.md`](data/README.md) and [`data/processed/README.md`](data/processed/README.md). Yahoo Finance is convenient, not a vendor of record. `XLC` and `XLRE` start later than the original sector SPDRs; notebook 02 drops incomplete rows. FRED high-yield OAS is only available for a recent window on the public CSV endpoint.

## Limitations

- Educational sample, not a point-in-time research database
- Adjusted closes from Yahoo can be revised
- French factors lag the price cache
- Daily OLS \(R^2\) is not a statement about expected alpha
- GBM in notebook 04 is a cartoon: SPY has fat tails and clustered volatility
- No transaction costs, borrow, or live execution

## Future directions

- Track B: return distributions, bootstrap CLT, efficient frontier, risk parity
- Track C: ACF, random walk tests, rolling vol, a first GARCH notebook
- Stochastic volatility, jumps, and American exercise after the Black–Scholes drills
- Optional: `arch`, QuantLib, and a small test that notebook outputs stay executable in CI

## How to reproduce

```bash
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python scripts/download_data.py
python scripts/build_notebooks.py
jupyter nbconvert --to notebook --execute --inplace notebooks/*.ipynb
python scripts/make_figures.py
pytest -q
```

| Artifact | Path |
|----------|------|
| Processed cache | `data/processed/*.parquet` |
| Curriculum notebooks | `notebooks/*.ipynb` |
| README figures | `reports/figures/` |
| Download script | `scripts/download_data.py` |

## Project layout

```
quant-math/
  notebooks/          learn-to-code lessons with checkers
  exercises/          student stubs and solutions
  src/quant_math/     loaders, returns, linear algebra, stochastic tools, checkers
  scripts/            download, notebook build, exercise checks, README figures
  data/processed/     committed parquet snapshot
  reports/figures/    hero figures
  docs/curriculum.md  Tracks A–E
  tests/              return and linear-algebra checks
```

## Acknowledgments

Price histories via Yahoo Finance. Factor returns from Kenneth French's Data Library. Rates, VIX, and credit spreads from FRED.

## License

MIT. See [LICENSE](LICENSE).
