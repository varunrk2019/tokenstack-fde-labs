"""Step 6. End of pilot: measure against the acceptance criteria in the statement of work (lab 16), decide go or no-go
with the numbers, and propose the next phase."""
import math


def wilson_low(c, n, z=1.96):
    p = c / n; return ((p + z * z / (2 * n)) - z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))) / (1 + z * z / n)


c, n = 183, 200
low = wilson_low(c, n)
print(f"accuracy: {c}/{n} = {c / n:.1%}, lower 95% bound {low:.1%}  target: 90% observed, lower bound 85%  -> {'MET' if c / n >= 0.9 and low >= 0.85 else 'NOT MET'}")
frt = [4, 6, 7, 9, 11, 12, 12, 13, 14, 14, 15, 16, 18, 22, 35, 48, 60, 95, 140, 300]      # minutes, a sample of 20
p80 = sorted(frt)[int(0.8 * len(frt)) - 1]
print(f"first-reply time: 80th percentile {p80} min  target: under 15 min for 80%  -> {'MET' if p80 < 15 else 'NOT MET'}")
print("handle time: 9.0 -> 5.4 min (-40%)  target: under 5 min  -> NOT MET (close)")
print("wrong-customer data shown: 0 in 4,812 replies (audit log)  target: zero  -> MET")
print("""
Recommendation: GO for production with email, with two conditions. First-reply time misses because replies wait in
the queue overnight: staffing, not the model; show the data. Handle time: 5.4 vs 5.0; propose fixing the two slowest
steps in phase 2. Phase 2 proposal: all 40 agents, plus WhatsApp (change request 01), priced from the measured cost.""")
