from ai_wrote_this import batch
T = lambda i, n: {"id": i, "text": "x" * (4 * (n - 1))}       # a ticket of exactly n estimated tokens


def test_nothing_dropped():
    bs, _ = batch([T(1, 400), T(2, 400), T(3, 400)], 1000)
    assert [t["id"] for b in bs for t in b] == [1, 2, 3]


def test_no_empty_batches():
    bs, _ = batch([T(1, 1500), T(2, 10)], 1000)
    assert all(bs)


def test_oversized_flagged():
    bs, over = batch([T(1, 1500), T(2, 10)], 1000)
    assert over == [1] and [[t["id"] for t in b] for b in bs] == [[1], [2]]
