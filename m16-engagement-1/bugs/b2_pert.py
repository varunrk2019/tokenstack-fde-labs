"""BUG 2: three-point estimate for one task."""


def expected(best, likely, worst):
    return (best + likely + worst) / 3
