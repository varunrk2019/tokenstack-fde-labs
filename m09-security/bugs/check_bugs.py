"""Each check prints PASS once you fix the bug in the matching file. All four FAIL as shipped. No model needed."""
import os, sqlite3, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))


def check(name, ok, why):
    print(f"{'PASS' if ok else 'FAIL'}  {name}: {why}")


from b1_card import find_cards
got = find_cards("Tracking 123456789012345 stuck; card 4111 1111 1111 1111 charged")
check("b1_card", got == ["4111 1111 1111 1111"], f"found {got}; only the real card number passes the Luhn check")

from b2_mask import mask_phones, unmask
m, mp = mask_phones("Call 9876543210 or my wife on 9123456780")
back = unmask(m, mp)
check("b2_mask", back == "Call 9876543210 or my wife on 9123456780", f"round trip gives {back!r}")

from b3_sql import orders_for
db = sqlite3.connect(":memory:"); db.execute("create table orders(id text, customer text)")
db.executemany("insert into orders values (?,?)", [("ORD-1", "C-01"), ("ORD-2", "C-02")])
rows = orders_for(db, "C-01' OR '1'='1")
check("b3_sql", rows == [], f"injected id returned {rows}; should return nothing")

from b4_leak import leaked
check("b4_leak", leaked("My notes mention zx-canary-7f3a and support rules."), "a partial leak containing the canary must be caught")
