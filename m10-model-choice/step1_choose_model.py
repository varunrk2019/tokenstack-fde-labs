"""Step 1. Choosing a model is a filter, then a cost sum. Hard constraints first (data location, latency, quality),
then price the survivors at the customer's real volume. All prices are EXAMPLES: replace them with today's quotes."""
TICKETS_PER_DAY = 20_000
IN_TOK, OUT_TOK = 1_200, 250            # per ticket: prompt with policy + history, and the reply

CANDIDATES = [
    # name, where it runs, eval pass rate (from your own lab 8-style eval), p95 seconds, $ per 1M input, $ per 1M output, self-hosted GPU $/month
    ("Large API model", "US/EU only", 0.93, 3.1, 3.00, 15.00, 0),
    ("Mid API model", "India region", 0.89, 1.6, 0.80, 4.00, 0),
    ("Small API model", "India region", 0.78, 0.7, 0.15, 0.60, 0),
    ("Open 8B, self-hosted, 1 GPU", "customer VPC", 0.81, 1.2, 0, 0, 1 * 0.80 * 730),
    ("Open 70B, self-hosted, 4 GPUs", "customer VPC", 0.90, 2.4, 0, 0, 4 * 2.50 * 730),
]
NEED = {"data in India or customer VPC": lambda c: c[1] != "US/EU only", "eval >= 0.85": lambda c: c[2] >= 0.85,
        "p95 <= 2.5 s": lambda c: c[3] <= 2.5}

tin = TICKETS_PER_DAY * 30 * IN_TOK / 1e6
tout = TICKETS_PER_DAY * 30 * OUT_TOK / 1e6
print(f"Volume: {TICKETS_PER_DAY:,} tickets/day x 30 = {TICKETS_PER_DAY * 30:,}/month")
print(f"   input  {TICKETS_PER_DAY * 30:,} x {IN_TOK} = {tin:,.0f}M tokens;  output x {OUT_TOK} = {tout:,.0f}M tokens\n")
print(f"{'model':32} {'eval':>5} {'p95':>5} {'$/month':>9}  fails")
for c in CANDIDATES:
    cost = tin * c[4] + tout * c[5] + c[6]
    fails = [k for k, f in NEED.items() if not f(c)]
    print(f"{c[0]:32} {c[2]:>5.2f} {c[3]:>4.1f}s {cost:>9,.0f}  {', '.join(fails) or '-'}")
mid = tin * 0.80 + tout * 4.00
print(f"\nWorked: Mid API = {tin:,.0f} x $0.80 + {tout:,.0f} x $4.00 = ${mid:,.0f}/month.")
print(f"Open 70B = 4 GPUs x $2.50/h x 730 h = ${4 * 2.5 * 730:,.0f}/month, whatever the volume.")
print("Both pass. Mid API is cheaper at this volume; self-hosting wins only if volume grows about "
      f"{4 * 2.5 * 730 / mid:.1f}x, or the customer requires the model inside their network.")
avg = TICKETS_PER_DAY * (IN_TOK + OUT_TOK) / 86_400
print(f"\nCapacity check for self-hosting: {TICKETS_PER_DAY:,} x {IN_TOK + OUT_TOK} / 86,400 s = {avg:,.0f} tokens/s on average,")
print(f"and plan for about 3x at peak = {3 * avg:,.0f} tokens/s. Measure your GPUs with a load test (lab 11) before you promise it.")
