from limiter import Limiter


def test_burst_then_block():
    l = Limiter(5, 1.0)
    assert [l.allow("a", 0.0) for _ in range(6)] == [True] * 5 + [False]


def test_refill():
    l = Limiter(5, 1.0)
    for _ in range(5): l.allow("a", 0.0)
    assert l.allow("a", 1.0) is True and l.allow("a", 1.0) is False


def test_never_above_capacity():
    l = Limiter(2, 1.0)
    l.allow("a", 0.0)
    assert [l.allow("a", 100.0) for _ in range(3)] == [True, True, False]


def test_customers_are_separate():
    l = Limiter(1, 1.0)
    assert l.allow("a", 0.0) and l.allow("b", 0.0) and not l.allow("a", 0.0)
