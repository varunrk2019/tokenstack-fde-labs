"""BUG 3: test questions needed to measure an accuracy p within +/- margin at 95% confidence."""
import math


def n_for_margin(p, margin, z=1.96):
    return math.ceil(z * p * (1 - p) / margin ** 2)
