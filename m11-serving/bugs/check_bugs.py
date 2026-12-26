"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import os, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_littles import in_flight
v = in_flight(2.0, 6000)
check("b1_littles", abs(v - 12) < 1e-9, f"2 req/s with 6,000 ms latency gives {v:g} in flight; expected 12")

from b2_retry import should_retry
got = {c: should_retry(c) for c in (400, 401, 404, 429, 500, 503)}
want = {400: False, 401: False, 404: False, 429: True, 500: True, 503: True}
check("b2_retry", got == want, f"got {got}")

from b3_breaker import Breaker
b = Breaker()
for t in range(3): b.record(False, t)
check("b3_breaker", (not b.allow(10)) and b.allow(40), f"blocked at t=10: {not b.allow(10)}, allowed a test call at t=40: {b.allow(40)}")

from b4_verify import verify
sys.path.insert(0, os.path.dirname(HERE)); from airgap import make_manifest
d = tempfile.mkdtemp(); p = os.path.join(d, "w.bin"); open(p, "wb").write(b"a" * 1000)
m = make_manifest(d); open(p, "r+b").write(b"b")
check("b4_verify", verify(d, m) == ["changed w.bin"], f"one byte changed, same size: verify says {verify(d, m)}")
