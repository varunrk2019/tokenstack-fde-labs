"""Step 2: a language model picks the next token from a probability list. No model needed here: numpy only."""
import numpy as np
rng = np.random.default_rng(7)


def softmax(logits, temperature=1.0):
    z = np.array(logits, dtype=float) / temperature
    z = z - z.max()                       # subtract the max so exp() never overflows
    e = np.exp(z)
    return e / e.sum()


vocab = ["Friday", "Monday", "tomorrow", "banana"]
logits = [2.0, 1.0, 0.0, -2.0]           # raw scores the model gives each candidate next word
print("Sentence so far: 'Please send the invoice by ...'\n")
print(f"{'temperature':>11s}  " + "  ".join(f"{v:>9s}" for v in vocab))
for t in [0.2, 0.5, 1.0, 1.5]:
    p = softmax(logits, t)
    print(f"{t:>11.1f}  " + "  ".join(f"{x:>9.3f}" for x in p))
print("\nLow temperature: almost always 'Friday'. High temperature: even 'banana' gets a chance.")


def top_p_filter(p, top_p):
    order = np.argsort(p)[::-1]           # most likely first
    keep, total = [], 0.0
    for i in order:
        keep.append(i); total += p[i]
        if total >= top_p: break
    q = np.zeros_like(p); q[keep] = p[keep]
    return q / q.sum()


p = softmax(logits, 1.0)
q = top_p_filter(p, 0.9)
print("\nTop-p 0.9 keeps the smallest set of words whose probabilities add up to 0.9:")
for v, a, b in zip(vocab, p, q):
    print(f"  {v:9s} before {a:.3f}  after {b:.3f}")
counts = {v: 0 for v in vocab}
for _ in range(1000):
    counts[vocab[rng.choice(len(vocab), p=q)]] += 1
print("1,000 samples after top-p:", counts)

# A tiny character-level 'language model': counts which character follows which.
text = open("data/corpus.txt").read().lower()
chars = sorted(set(text)); idx = {c: i for i, c in enumerate(chars)}
counts2 = np.full((len(chars), len(chars)), 0.01)   # tiny smoothing so unseen pairs are rare, not impossible
for a, b in zip(text, text[1:]):
    counts2[idx[a], idx[b]] += 1
logp = np.log(counts2 / counts2.sum(1, keepdims=True))
for t in [0.3, 1.0, 2.0]:
    c, out = "t", "t"
    for _ in range(70):
        pr = softmax(logp[idx[c]], t)
        c = chars[rng.choice(len(chars), p=pr)]
        out += c
    print(f"\nbigram model, temperature {t}: {out!r}")
print("\nReal models do the same thing with a 100,000+ token vocabulary and billions of learned weights.")
