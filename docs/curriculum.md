# Curriculum

The long goal is stochastic calculus for pricing and hedging. The path there is linear algebra, probability, and processes, each tied to a market object you can plot.

## Track A — Linear algebra (now)

| Notebook | Math | Market object |
|----------|------|----------------|
| `00_setup_and_first_plots` | arrays, indexing, plotting | prices and log returns |
| `01_linear_algebra_portfolios` | vectors, inner products, quadratic forms | weights, portfolio return, variance |
| `02_covariance_and_pca` | Gram matrices, eigenvalues | correlation, market mode, sector factors |
| `03_least_squares_and_factors` | projections, normal equations | CAPM beta, Fama–French |

## Track B — Probability and optimization (next)

- Return distributions, fat tails, QQ plots
- LLN / CLT on bootstrapped portfolio means
- Mean–variance geometry and the efficient frontier
- Constrained optimization and risk parity as a linear-algebra problem

## Track C — Time series

- Stationarity, ACF/PACF
- Random walks vs mean reversion
- Rolling volatility and a first GARCH look

## Track D — Stochastic processes

- Scaled random walks → Brownian motion
- Geometric Brownian motion and why log returns appear
- Quadratic variation as the reason Ito calculus is not ordinary calculus

## Track E — Stochastic calculus

- Ito integral as a limit of left-point sums
- Ito's lemma on \(f(t, S_t)\)
- Black–Scholes PDE from a hedged portfolio
- Monte Carlo vs closed form
- A first look at local vol / stochastic vol as modeling choices

Each later notebook should keep the same pattern: state the math, code it from NumPy, then check it against a library and a picture.
