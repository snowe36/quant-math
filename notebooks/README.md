# Notebooks

Work them in order. Each one states the math, codes it from NumPy, then draws the market picture.

| Notebook | You learn | You plot |
|----------|-----------|----------|
| [00 · Setup and first plots](00_setup_and_first_plots.ipynb) | prices, simple vs log returns | growth of 100, return histogram, yield overlay |
| [01 · Linear algebra of portfolios](01_linear_algebra_portfolios.ipynb) | weights, inner products, quadratic forms | SPY–TLT curve, risk contributions |
| [02 · Covariance and PCA](02_covariance_and_pca.ipynb) | Gram matrices, eigenvectors | correlation heatmap, scree plot, PC loadings |
| [03 · Least squares and factors](03_least_squares_and_factors.ipynb) | projections, CAPM, Fama–French | beta scatter, factor \(R^2\) |
| [04 · Random walks preview](04_random_walks_preview.ipynb) | \(\sqrt{\Delta t}\) scaling, GBM | Brownian paths, quadratic variation |

Rebuild from source with `python scripts/build_notebooks.py`. The committed notebooks already include executed figures.
