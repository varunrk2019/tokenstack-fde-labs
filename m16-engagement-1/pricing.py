"""Shared cost numbers. Every price here is an EXAMPLE for the arithmetic, not a quote: check current vendor prices."""
USD_INR = 85.0                       # example exchange rate
PRICE_IN, PRICE_OUT = 2.50, 10.00    # example $ per million input / output tokens for a mid-size hosted model
TURNS, IN_PER_TURN, OUT_PER_TURN = 6, 2500, 250   # a status conversation: 6 turns, context grows to ~2,500 tokens a turn
OVERHEAD = 1.20                      # +20% for retries, guard calls and evaluation samples


def cost_per_conversation_inr():
    usd = TURNS * (IN_PER_TURN * PRICE_IN + OUT_PER_TURN * PRICE_OUT) / 1e6
    return usd * OVERHEAD * USD_INR


def inr(x):
    """Indian digit grouping: 1080000 -> '₹10,80,000'."""
    neg, x = x < 0, abs(round(x))
    s = str(x)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        head = ",".join([head[max(0, i - 2):i] for i in range(len(head), 0, -2)][::-1])
        s = head + "," + tail
    return ("-" if neg else "") + "₹" + s
