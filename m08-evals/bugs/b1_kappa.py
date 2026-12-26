"""BUG 1: 'kappa' that forgets chance. Two graders who say 'pass' 90% of the time agree a lot just by luck."""


def kappa(a, b):
    return sum(x == y for x, y in zip(a, b)) / len(a)
