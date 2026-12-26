# Lab 8 bugs, explained

**b1_kappa.** Raw agreement ignores luck. If both graders say "pass" 90% of the time, they agree 0.9 x 0.9 + 0.1 x 0.1 = 0.82 of the time by chance. Observed 0.8 is then slightly WORSE than chance: kappa = (0.8 - 0.82) / (1 - 0.82) = -0.111, even though "80% agreement" sounds good.

**b2_percentile.** Taking `xs[int(n * p / 100)]` for 10 values and p = 50 picks position 5, the 6th value. The usual definition interpolates between positions 4 and 5: (n - 1) x 0.5 = 4.5, so 5 + (6 - 5) x 0.5 = 5.5. With few samples, the wrong index overstates p95 badly.

**b3_check.** Models capitalise freely ("UPI", "Another Method"). Compare lower-cased text, and consider small normalisations (extra spaces, "7 days" vs "seven days") so the check measures meaning, not formatting.

**b4_gate.** An average can hide a single serious failure. A run that promises a customer something forbidden must be blocked even if it passes more items overall. Gate on hard rules (forbidden promises = 0, category accuracy) AND the average.
