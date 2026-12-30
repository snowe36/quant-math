# Notebooks

Work them in order. Each lesson has markdown, a worked code cell, a **Read the code** note, and a drill with a checker.

| Notebook | You learn | Drill |
|----------|-----------|-------|
| [00 · Setup and first plots](00_setup_and_first_plots.ipynb) | prices, simple vs log returns | write log returns |
| [01 · Linear algebra of portfolios](01_linear_algebra_portfolios.ipynb) | weights, inner products, quadratic forms | portfolio return and variance |
| [02 · Covariance and PCA](02_covariance_and_pca.ipynb) | Gram matrices, eigenvectors | covariance from the definition |
| [03 · Least squares and factors](03_least_squares_and_factors.ipynb) | projections, CAPM, Fama–French | OLS slope with intercept |
| [04 · Random walks preview](04_random_walks_preview.ipynb) | \(\sqrt{\Delta t}\) scaling, GBM | quadratic variation |
| [05 · Brownian motion](05_brownian_motion.ipynb) | definition of \(W\), independent increments | quadratic variation |
| [06 · The Ito integral](06_ito_integral.ipynb) | left vs right sums | \(\int W\,dW\) |
| [07 · Ito's lemma](07_ito_lemma.ipynb) | second-order chain rule, GBM | terminal GBM prices |
| [08 · Black–Scholes](08_black_scholes.ipynb) | closed form and Monte Carlo | call price both ways |

How to test yourself: [`docs/practice.md`](../docs/practice.md). Plain-Python versions of the drills live in [`exercises/`](../exercises/).
