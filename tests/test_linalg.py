import numpy as np
import pandas as pd

from quant_math.linalg import ols, pca_from_covariance, portfolio_variance, sample_covariance


def test_portfolio_variance_matches_quadratic_form():
    cov = np.array([[0.04, 0.01], [0.01, 0.09]])
    w = np.array([0.6, 0.4])
    expected = 0.6**2 * 0.04 + 0.4**2 * 0.09 + 2 * 0.6 * 0.4 * 0.01
    np.testing.assert_allclose(portfolio_variance(w, cov), expected)


def test_sample_covariance_matches_pandas():
    rng = np.random.default_rng(0)
    returns = pd.DataFrame(rng.normal(size=(200, 3)), columns=list("ABC"))
    ours = sample_covariance(returns)
    pd.testing.assert_frame_equal(ours, returns.cov(), check_exact=False, rtol=1e-12)


def test_pca_explained_variance_sums_to_one():
    cov = pd.DataFrame(
        [[0.04, 0.01, 0.00], [0.01, 0.09, 0.02], [0.00, 0.02, 0.05]],
        index=list("XYZ"),
        columns=list("XYZ"),
    )
    explained, loadings = pca_from_covariance(cov)
    np.testing.assert_allclose(explained.sum(), 1.0)
    gram = loadings.to_numpy().T @ loadings.to_numpy()
    np.testing.assert_allclose(gram, np.eye(3), atol=1e-12)
    for col in loadings.columns:
        k = loadings[col].abs().idxmax()
        assert loadings.loc[k, col] > 0


def test_ols_recovers_known_line():
    x = np.linspace(-2, 2, 50)
    y = 1.5 + 2.0 * x
    fit = ols(y, x)
    np.testing.assert_allclose(fit["beta"], [1.5, 2.0], atol=1e-10)
    np.testing.assert_allclose(fit["r2"], 1.0)
