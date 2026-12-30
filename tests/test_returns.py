import numpy as np
import pandas as pd

from quant_math.returns import log_returns, simple_returns


def test_simple_and_log_returns_agree_for_small_moves():
    prices = pd.Series([100.0, 101.0, 100.5], index=pd.date_range("2020-01-01", periods=3))
    simple = simple_returns(prices)
    log = log_returns(prices)
    np.testing.assert_allclose(np.log1p(simple), log, rtol=1e-12)


def test_log_returns_sum_to_total_log_move():
    prices = pd.Series([100.0, 110.0, 121.0], index=pd.date_range("2020-01-01", periods=3))
    total = np.log(prices.iloc[-1] / prices.iloc[0])
    np.testing.assert_allclose(log_returns(prices).sum(), total)
