"""Exercise 2: route by query shape. If the question contains an error code, trust keyword search more."""
import re
import _path
from hybrid import Hybrid, evaluate, load_golden

CODE = re.compile(r"\b[A-Z]{2,5}-\d{2,5}\b|\berror \d{3}\b", re.I)
h, g = Hybrid(), load_golden()


def routed(q):
    if CODE.search(q):
        return h.search(q, 3, "weighted", alpha=0.2)    # 80% BM25
    return h.search(q, 3, "rrf")


for name, fn in [("rrf everywhere", lambda q: h.search(q, 3, "rrf")), ("routed", routed)]:
    r = evaluate(fn, g)
    print(f"{name:15s} exact {r['exact'][1]:.2f}  paraphrase {r['paraphrase'][1]:.2f}  all {r['all'][1]:.2f}  (MRR)")
print("\nA rule you can explain to a customer beats a clever one you can't. Log which path each query took.")
