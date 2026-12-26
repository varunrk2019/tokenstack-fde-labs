"""Step 3. After go-live: watch quality and input drift every week. The population stability index (PSI) compares
this week's mix of question types with the mix the system was evaluated on. Worked by hand."""
import math
BASE = {"status": 0.62, "documents": 0.20, "emi": 0.10, "complaint": 0.08}       # the eval set's mix
WEEKS = {"week 1": {"status": 0.60, "documents": 0.22, "emi": 0.10, "complaint": 0.08},
         "week 4": {"status": 0.55, "documents": 0.21, "emi": 0.12, "complaint": 0.12},
         "week 8": {"status": 0.38, "documents": 0.17, "emi": 0.10, "complaint": 0.10, "top_up": 0.25}}
ACC = {"week 1": 0.91, "week 4": 0.90, "week 8": 0.83}


def psi(base, now, eps=1e-4):
    keys = set(base) | set(now)
    return sum((now.get(k, 0) - base.get(k, 0)) * math.log((now.get(k, 0) + eps) / (base.get(k, 0) + eps)) for k in keys)


for w, mix in WEEKS.items():
    p = psi(BASE, mix)
    flag = "stable" if p < 0.1 else ("watch" if p < 0.25 else "SHIFTED: re-evaluate")
    print(f"{w}: PSI {p:.3f} ({flag}), weekly sampled accuracy {ACC[w]:.0%}")
b, n = BASE["status"], WEEKS["week 4"]["status"]
print(f"""
One term, worked (week 4, status): (0.55 - 0.62) x ln(0.55 / 0.62) = {(n - b) * math.log(n / b):.4f}. Add all terms.
Week 8: a new question type, 'top_up' loans, is 25% of traffic and was never in the eval set; accuracy fell to 83%.
A category that was 0% in the eval set makes PSI jump (the small epsilon stands in for zero): that jump is the signal.
Rule of thumb: PSI under 0.1 stable, 0.1 to 0.25 watch, over 0.25 shifted. Add top-up questions to the eval set,
fix, and re-run the gate. Drift is usually the business changing, not the model.""")
