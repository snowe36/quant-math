import importlib.util
from pathlib import Path

from quant_math.checks import (
    check_bs_call,
    check_gbm_terminal,
    check_ito_W_dW,
    check_log_returns,
    check_mc_call,
    check_portfolio_return,
    check_portfolio_variance,
    check_quadratic_variation,
)

ROOT = Path(__file__).resolve().parents[1]


def _load(name: str):
    path = ROOT / "exercises" / "solutions" / name
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def test_solution_drills_pass():
    s00 = _load("00_log_returns.py")
    s01 = _load("01_portfolio.py")
    s05 = _load("05_quadratic_variation.py")
    s06 = _load("06_ito_integral.py")
    s07 = _load("07_gbm.py")
    s08 = _load("08_black_scholes.py")
    assert check_log_returns(s00.log_returns)
    assert check_portfolio_return(s01.portfolio_return)
    assert check_portfolio_variance(s01.portfolio_variance)
    assert check_quadratic_variation(s05.quadratic_variation)
    assert check_ito_W_dW(s06.ito_W_dW)
    assert check_gbm_terminal(s07.gbm_terminal)
    assert check_bs_call(s08.bs_call)
    assert check_mc_call(s08.mc_call)
