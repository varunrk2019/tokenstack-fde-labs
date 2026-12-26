"""Step 4. A self-improving loop, done safely: look at failures on a training set, propose one change at a time, keep
it only if it helps on a separate validation set, and report the final score on a test set it never saw.
The 'classifier' here is simple keyword rules, so every number is exact."""
import random
random.seed(7)
LABELS = {"refund": ["refund", "money back", "return"], "late": ["late", "where is", "not arrived"], "damaged": ["broken", "cracked", "damaged"]}
CAND = {"refund": ["reimburse", "charge back", "cancel and refund"], "late": ["delayed", "still waiting", "hasn't come"], "damaged": ["shattered", "dented", "torn"]}
PHR = {l: LABELS[l] + CAND[l] for l in LABELS}
NEW = {"refund": ["want my money returned"], "late": ["lost in transit"], "damaged": ["leaking"]}     # only real users say these
def make(n, extra=False):
    out = []
    for _ in range(n):
        l = random.choice(list(PHR)); words = PHR[l] + (NEW[l] if extra else [])
        out.append((f"my order {random.choice(words)} please help", l))
    return out
train, val, test = make(200), make(100), make(100, extra=True)

def predict(rules, t):
    for l, words in rules.items():
        if any(w in t for w in words): return l
    return "other"
acc = lambda rules, data: sum(predict(rules, t) == y for t, y in data) / len(data)

rules = {l: list(w) for l, w in LABELS.items()}
tried = set()
print(f"start: train {acc(rules, train):.0%}  validation {acc(rules, val):.0%}")
for rnd in range(1, 12):
    misses = [(t, y) for t, y in train if predict(rules, t) != y and next(p for p in CAND[y] if p in t) not in tried]
    if not misses: break
    t, y = misses[0]
    phrase = next(p for p in CAND[y] if p in t); tried.add(phrase)
    trial = {l: list(w) for l, w in rules.items()}; trial[y].append(phrase)
    before, after = acc(rules, val), acc(trial, val)
    keep = after > before
    print(f"round {rnd}: add '{phrase}' to {y:8} validation {before:.0%} -> {after:.0%}  {'KEEP' if keep else 'drop'}")
    if keep: rules = trial
print(f"\nfinal: train {acc(rules, train):.0%}  validation {acc(rules, val):.0%}  TEST {acc(rules, test):.0%} (never used for any choice)")
print("""
Test is lower because real users said things nobody had in the training or validation data. That gap is why the
final number must come from data the loop never touched, and why you keep collecting fresh examples after launch.
The same shape works for prompts: an LLM proposes a change from the failures, the eval decides. The rules: one change
at a time, a validation set to decide, a test set only for the final number, and a person approves what ships.""")
