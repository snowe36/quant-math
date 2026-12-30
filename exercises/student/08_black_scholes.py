"""Drill: Black–Scholes call and a Monte Carlo check."""

import numpy as np


def bs_call(spot, strike, tenor, rate, sigma):
    """Return the Black–Scholes European call price."""
    # YOUR CODE HERE
    raise NotImplementedError


def mc_call(spot, strike, tenor, rate, sigma, n_paths, seed):
    """Discount the average call payoff under the risk-neutral GBM."""
    # YOUR CODE HERE
    raise NotImplementedError
