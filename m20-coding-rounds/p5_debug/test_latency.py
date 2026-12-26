from latency import parse, p95, report


def test_parse_ms(): assert parse("2026-12-20T10:00:01Z GET /orders 200 123ms")["ms"] == 123
def test_p95_nearest_rank():
    assert p95(list(range(1, 21))) == 19          # nearest rank: ceil(0.95 x 20) = 19th value
def test_500_counts_as_error():
    r = report(["t GET /a 500 10ms", "t GET /a 200 10ms"])
    assert r["/a"]["error_rate"] == 0.5
def test_p95_small_list():
    assert p95([5]) == 5
