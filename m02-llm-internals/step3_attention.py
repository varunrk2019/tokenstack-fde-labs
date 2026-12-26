"""Step 3: attention by hand. Each token looks at the others and takes a weighted mix of them."""
import numpy as np
np.set_printoptions(precision=2, suppress=True)

tokens = ["deposit", "at", "the", "bank"]
# Toy 4-number vectors. In a real model these are learned and have thousands of numbers.
X = np.array([[1.0, 0.0, 1.0, 0.0],    # deposit  (money-ish)
              [0.0, 0.2, 0.0, 0.1],    # at
              [0.0, 0.1, 0.0, 0.2],    # the
              [0.9, 0.1, 0.8, 0.3]])   # bank     (money-ish here)
rng = np.random.default_rng(0)
d = 4
Wq, Wk, Wv = (np.eye(d) + 0.1 * rng.standard_normal((d, d)) for _ in range(3))
Q, K, V = X @ Wq, X @ Wk, X @ Wv
scores = Q @ K.T / np.sqrt(d)                      # how much each token 'matches' each other token
mask = np.triu(np.ones_like(scores), 1) * -1e9      # causal mask: a token may not look at future tokens
w = np.exp(scores + mask); w = w / w.sum(1, keepdims=True)
print("Attention weights (row = token looking, column = token looked at):")
print("          " + "  ".join(f"{t:>8s}" for t in tokens))
for t, row in zip(tokens, w):
    print(f"{t:>8s}  " + "  ".join(f"{x:>8.2f}" for x in row))
print("\n'bank' puts most weight on 'deposit' (and itself), so its new vector is pulled toward 'money', not 'river'.")
out = w @ V
print("New vector for 'bank':", out[-1])
print("\nCost note: scores is n x n. 1,000 tokens = 1,000,000 scores per head per layer; 100,000 tokens = 10 billion.")
