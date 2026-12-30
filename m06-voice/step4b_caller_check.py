"""Step 4b. Check who is calling before you share an order or give money. No model needed.
Everyone below says the same order number, ORD-1004. Only the customer who gets the code on their own phone passes."""
import json, os
from voice import HERE
from caller_check import CallerCheck, order_facts

ORDERS = json.load(open(os.path.join(HERE, "data", "orders.json")))
oid = "ORD-1004"; order = ORDERS[oid]; owner = order["customer"]
phones = {}                                                # stands in for the text message that reaches the owner's phone
now = [0.0]                                                # a pretend clock, so the late case needs no waiting
check = CallerCheck(send=lambda cust, code: phones.__setitem__(cust, code), clock=lambda: now[0])


def other(code):                                           # any code that is not the right one
    return f"{(int(code) + 1) % 1_000_000:06d}"


def show(who, ok, want):
    facts = order_facts(oid, order, ok)
    leaked = not ok and ("USB-C" in facts or "Rs" in facts)
    print(f"{who:42} {'shares the order' if ok else 'refused':17} {'ok' if ok == want and not leaked else 'WRONG'}")
    assert ok == want and not leaked


check.start(owner); show("the customer types the code", check.confirm(owner, phones[owner]), True)
show("the same code used again", check.confirm(owner, phones[owner]), False)
check.start(owner); show("a stranger who only knows the order number", check.confirm(owner, other(phones[owner])), False)
check.start(owner); now[0] += 301; show("the right code after five minutes", check.confirm(owner, phones[owner]), False)
check.start(owner)
for _ in range(3): check.confirm(owner, other(phones[owner]))
show("the right code after three wrong ones", check.confirm(owner, phones[owner]), False)
print("\nWithout the check the model never sees the order or the credit, so a clever caller can't talk it out of them.")
print("In production: limit how many codes you send, log every attempt, and hand a failed caller to a person.")
