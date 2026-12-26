"""Step 7. The pilot report: what changed for the reviewers, what it costs, and what must be true before go-live.
Time and cost figures are EXAMPLES to show the arithmetic."""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__))
recs = json.load(open(os.path.join(HERE, "data", "recommendations.json")))
n = len(recs); auto_ready = sum(r == "approve" for r in recs.values())
before_min, after_min = 25, 6                       # nurse minutes per case: read everything vs confirm a prepared summary (example)
tokens_in, tokens_out, price_in, price_out = 2400, 500, 2.50, 10.00      # per case, example $ per million tokens
cost = (tokens_in * price_in + tokens_out * price_out) / 1e6 * 85
print(f"{n} cases: {auto_ready} ready for a reviewer to confirm, {n - auto_ready} need information or a clinician")
print(f"nurse time: {before_min} -> {after_min} min per case = {(before_min - after_min) * 1000 / 60:,.0f} hours saved per 1,000 cases")
print(f"model cost: ₹{cost:.2f} per case (example prices), ₹{cost * 1000:,.0f} per 1,000 cases")
print("""
First: fix the unsafe approval from step 6 and re-run the evaluation (exercise 1).
Before go-live (modules that cover each):
  - 200+ labelled cases, zero unsafe approvals, agreed with the medical director        (8, 16)
  - patient data masked in logs, prompts checked for injection from letters            (9)
  - signed-in reviewer's rights only, audit log of every recommendation and decision   (15)
  - CI eval gate and canary for prompt or rule changes                                 (13)
  - the payer's policy owner signs off the coded rules in step 3                        (16, 17)
The system prepares; people decide. That line is the product.""")
