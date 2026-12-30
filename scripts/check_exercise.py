#!/usr/bin/env python3
"""Run coding drills in exercises/student or exercises/solutions."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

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

DRILLS = {
    "00": [("00_log_returns.py", [("log_returns", check_log_returns)])],
    "01": [
        (
            "01_portfolio.py",
            [
                ("portfolio_return", check_portfolio_return),
                ("portfolio_variance", check_portfolio_variance),
            ],
        )
    ],
    "05": [("05_quadratic_variation.py", [("quadratic_variation", check_quadratic_variation)])],
    "06": [("06_ito_integral.py", [("ito_W_dW", check_ito_W_dW)])],
    "07": [("07_gbm.py", [("gbm_terminal", check_gbm_terminal)])],
    "08": [
        (
            "08_black_scholes.py",
            [("bs_call", check_bs_call), ("mc_call", check_mc_call)],
        )
    ],
}


def load_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def run_folder(folder: Path, keys: list[str]) -> int:
    failed = 0
    ran = 0
    for key in keys:
        for filename, checks in DRILLS[key]:
            path = folder / filename
            print(f"\n== {path.relative_to(ROOT)} ==")
            module = load_module(path)
            for attr, checker in checks:
                ran += 1
                ok = checker(getattr(module, attr, None))
                if not ok:
                    failed += 1
    print(f"\n{ran - failed}/{ran} checks passed")
    return 0 if failed == 0 else 1


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("drill", nargs="?", help="Drill id such as 06. Default: all.")
    parser.add_argument(
        "--solutions",
        action="store_true",
        help="Check exercises/solutions instead of exercises/student.",
    )
    args = parser.parse_args()
    folder = ROOT / "exercises" / ("solutions" if args.solutions else "student")
    keys = [args.drill] if args.drill else sorted(DRILLS)
    unknown = [k for k in keys if k not in DRILLS]
    if unknown:
        raise SystemExit(f"unknown drill {unknown[0]!r}; choose from {sorted(DRILLS)}")
    raise SystemExit(run_folder(folder, keys))


if __name__ == "__main__":
    main()
