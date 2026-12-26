"""Step 2. The value case, worked: what the current process costs, what the AI saves, what it costs to run, and how
long until it pays back. Then the same with worse assumptions, because the customer's CFO will ask.
All money figures are EXAMPLES."""
from pricing import cost_per_conversation_inr, inr

VOLUME, MINUTES, COST_PER_HOUR = 12_000, 9, 600          # queries/month, handle time, loaded agent cost in rupees (example)
PLATFORM_RUN = 1_50_000                                   # hosting, monitoring, support per month (example)
BUILD = 30_00_000                                         # one-off build and rollout (example)


def case(name, deflect, assist_saving):
    hours = VOLUME * MINUTES / 60
    saved_h = deflect * hours + (1 - deflect) * hours * assist_saving
    saved = saved_h * COST_PER_HOUR
    run = VOLUME * cost_per_conversation_inr() + PLATFORM_RUN
    net = saved - run
    payback = BUILD / net if net > 0 else float("inf")
    print(f"{name:9} deflect {deflect:.0%}, assist saves {assist_saving:.0%} of time: saves {saved_h:,.0f} h = {inr(saved)}; "
          f"run {inr(run)}; net {inr(net)}/month; payback {payback:.1f} months")


hours = VOLUME * MINUTES / 60
print(f"today: {VOLUME:,} queries x {MINUTES} min = {hours:,.0f} agent hours = {inr(hours * COST_PER_HOUR)} a month")
print(f"model cost per conversation: ₹{cost_per_conversation_inr():.2f} (step 6 shows the working)\n")
case("expected", 0.35, 0.30)
case("worse", 0.20, 0.20)
case("bad", 0.10, 0.10)
print("""
Show all three. If the 'bad' case doesn't pay back, say so: the honest answer is to start smaller or not at all.
Saved hours only become saved money if the customer redeploys people or avoids hiring; agree which with them.""")
