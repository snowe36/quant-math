import numpy as np

from quant_math.stoch import (
    brownian_paths,
    bs_call,
    bs_put,
    gbm_paths,
    ito_W_dW,
    mc_call,
    quadratic_variation,
)


def test_brownian_starts_at_zero_and_has_unit_variance():
    t, W = brownian_paths(4000, 250, t_end=1.0, seed=1)
    assert t[0] == 0.0 and t[-1] == 1.0
    np.testing.assert_allclose(W[:, 0], 0.0)
    np.testing.assert_allclose(W[:, -1].mean(), 0.0, atol=0.05)
    np.testing.assert_allclose(W[:, -1].var(), 1.0, atol=0.08)


def test_quadratic_variation_of_brownian_motion_is_near_horizon():
    _, W = brownian_paths(1, 4000, seed=2)
    qv = quadratic_variation(W[0])
    assert abs(qv - 1.0) < 0.08


def test_ito_identity_for_W_dW():
    _, W = brownian_paths(1, 5000, seed=3)
    path = W[0]
    left = ito_W_dW(path)
    identity = 0.5 * (path[-1] ** 2 - 1.0)
    assert abs(left - identity) < 0.04


def test_gbm_stays_positive():
    _, paths = gbm_paths(100.0, 0.08, 0.2, n_paths=20, n_steps=100, seed=4)
    assert np.all(paths > 0)


def test_black_scholes_put_call_parity():
    call = bs_call(100.0, 95.0, 0.75, 0.03, 0.25)
    put = bs_put(100.0, 95.0, 0.75, 0.03, 0.25)
    parity = call - put
    expected = 100.0 - 95.0 * np.exp(-0.03 * 0.75)
    np.testing.assert_allclose(parity, expected, rtol=1e-10)


def test_monte_carlo_call_near_black_scholes():
    analytic = bs_call(100.0, 100.0, 1.0, 0.05, 0.2)
    mc = mc_call(100.0, 100.0, 1.0, 0.05, 0.2, n_paths=80_000, seed=5)
    assert abs(mc - analytic) < 0.2
