"""Who is calling? An order number is not proof: anyone can say one. So before the agent shares an order or gives money,
it sends a one-time code to the phone number already on the account, and the caller types it on the keypad.
The number a call comes from isn't proof either, because caller ID can be faked."""
import hmac, json, secrets, time


class CallerCheck:
    def __init__(self, send, ttl_s=300, max_tries=3, clock=time.time):
        self.send, self.ttl, self.max_tries, self.clock = send, ttl_s, max_tries, clock
        self.open = {}                                     # customer id -> [code, expires at, tries left]

    def start(self, customer_id):
        """Send a new code to the phone ON FILE for this customer, never to a number the caller gives."""
        code = f"{secrets.randbelow(1_000_000):06d}"
        self.open[customer_id] = [code, self.clock() + self.ttl, self.max_tries]
        self.send(customer_id, code)

    def confirm(self, customer_id, typed):
        """True once for the right code. A wrong, late, used or fourth try is False."""
        c = self.open.get(customer_id)
        if not c or self.clock() > c[1] or c[2] <= 0:
            return False
        c[2] -= 1
        if hmac.compare_digest(c[0], str(typed)):
            del self.open[customer_id]                     # one use only
            return True
        return False


def order_facts(order_id, order, verified):
    """What the model may see. Without the check: no order details and no credit, so it has nothing to give away."""
    if not verified:
        return "Caller not verified. Share no order details and give no money. Offer to connect them to a person."
    facts = f"Order {order_id}: {json.dumps(order)}"
    if order["days_late"] > 10:                            # money is decided in code (lab 5); the model only says it
        facts += f"\nAction already taken: delay credit of Rs {99 + round(0.1 * order['amount'])} added."
    return facts
