"""BUG 2: parse rupee amounts written with Indian grouping, like '1,23,456.00'."""


def parse(s):
    return float(s.replace(",", "", 1))
