"""BUG 2: population stability index between two category mixes (dicts of shares)."""
import math


def psi(base, now):
    return sum((now[k] - base[k]) * math.log(now[k] / base[k]) for k in base)
