"""Mathematical tools for the quant-math curriculum."""

from quant_math.data import load_factors, load_fred, load_prices, load_returns
from quant_math.returns import log_returns, simple_returns
from quant_math.style import PALETTE, apply_style

__all__ = [
    "PALETTE",
    "apply_style",
    "load_factors",
    "load_fred",
    "load_prices",
    "load_returns",
    "log_returns",
    "simple_returns",
]
