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

| Notebook | Math | You code |
|----------|------|----------|
| `04_random_walks_preview` | \(\sqrt{\Delta t}\) scaling, GBM cartoon | quadratic variation |
| `05_brownian_motion` | definition of \(W\), independent increments | quadratic variation |

## Track E — Stochastic calculus

| Notebook | Math | You code |
|----------|------|----------|
| `06_ito_integral` | left-point sums, \(\int W\,dW = (W_T^2-T)/2\) | Ito sum |
| `07_ito_lemma` | \(d(W^2)=2W\,dW+dt\), log of GBM | terminal GBM prices |
| `08_black_scholes` | closed form and risk-neutral Monte Carlo | call formula and MC |

Each notebook states the math, walks through the worked code, then asks you to write the function and run a checker. Practice notes: [`practice.md`](practice.md).
