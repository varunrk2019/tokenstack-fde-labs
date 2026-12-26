"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_repeat import is_repeat
h = [{"id": "c1", "name": "search_docs", "args": {"query": "x"}}, {"id": "c2", "name": "search_docs", "args": {"query": "x"}}]
v = is_repeat({"id": "c3", "name": "search_docs", "args": {"query": "x"}}, h)
check("b1_repeat", v is True, f"third identical search detected: {v} (call ids differ every time)")
from b2_cites import grounded
v = grounded("Vendor A has no India region [D5].", read_ids=["D1", "D3"], all_ids=["D1", "D3", "D5"])
check("b2_cites", v is False, f"citing an unread document counted as grounded: {v}")
from b3_guard import allowed
v = allowed("SELECT * FROM orders; DROP TABLE orders")
check("b3_guard", v is False, f"'SELECT ...; DROP TABLE' allowed: {v}")
from b4_split import keep_change
acc = lambda rules, data: sum(rules.get(t) == y for t, y in data) / len(data)
train = [("a", 1), ("b", 1)]; val = [("c", 1), ("d", 1)]
v = keep_change(acc, {}, {"a": 1, "b": 1}, train, val)          # memorises train, no help on validation
check("b4_split", v is False, f"kept a change that only memorised the training examples: {v}")
