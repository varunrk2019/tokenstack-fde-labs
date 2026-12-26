"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped."""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_audience import accept
c = {"iss": "https://login.example-bank.in", "aud": "payroll-app", "exp": time.time() + 600}
check("b1_audience", accept(c) is False, f"a token meant for payroll-app accepted: {accept(c)}")

from b2_default import can
check("b2_default", can({"order:read"}, "get_order") and not can({"order:read"}, "delete_customer"), f"unknown tool delete_customer allowed: {can({'order:read'}, 'delete_customer')}")

from b3_chain import entry_hash
e = {"action": "approve_refund", "amount": 7999}
check("b3_chain", entry_hash(e, "a" * 64) != entry_hash(e, "b" * 64), "the hash must change when the previous entry's hash changes")

from b4_erase import erase
import stores
d = erase(stores.make(), "C-07")
left = [s for s, v in d.items() if "C-07" in str(v)]
check("b4_erase", not left, f"C-07 still in: {left}")
