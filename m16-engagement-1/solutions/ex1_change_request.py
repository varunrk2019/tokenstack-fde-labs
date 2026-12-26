"""Exercise 1 solution: in week 6 the customer asks to add WhatsApp. Work out what it does to dates, price and risk,
and write the change request instead of quietly absorbing it."""
import math
import _path  # noqa: F401
from pricing import inr

ADD = [("WhatsApp Business API onboarding (customer's account)", 3, 7, 20), ("message templates approved by Meta", 2, 5, 10),
       ("channel adapter and tests", 2, 4, 7), ("evaluation of short-message replies", 1, 3, 5)]
mean = sum((o + 4 * m + p) / 6 for _, o, m, p in ADD)
sd = math.sqrt(sum(((p - o) / 6) ** 2 for _, o, m, p in ADD))
days80 = mean + 0.84 * sd
price = days80 / 5 * 2 * 1_80_000
print(f"extra work: {mean:.1f} days expected, {days80:.0f} days at 80% confidence (about {days80 / 5:.1f} weeks)")
print(f"price at ₹1,80,000 per person-week for 2 people: {inr(price)} (example rate)")
print(f"""
CHANGE REQUEST 01: add WhatsApp as a second channel
Requested by: the customer's support head, week 6
Effect on dates: go-live moves from week 10 to week {10 + math.ceil(days80 / 5)}, or WhatsApp moves to phase 2 with no change to week 10
Effect on price: {inr(price)}
New dependencies: the customer's WhatsApp Business account and Meta template approval (outside our control)
New risk: template approval can take weeks; replies outside 24 hours need approved templates
Recommendation: keep week 10 for email, start the WhatsApp account and templates now, build it in phase 2
Decision: ________  (needs the named approver from the statement of work)""")
