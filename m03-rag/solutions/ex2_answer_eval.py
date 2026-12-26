"""Exercise 2 solution: end-to-end answer evaluation. Does the answer contain the expected fact,
and does the bot refuse when it should?"""
import _path, json, os
from rag import Index, make_chunks, answer
GOLD = json.load(open(os.path.join(os.path.dirname(_path.__file__), "..", "data", "golden.json")))
idx = Index(make_chunks())
right = refused_ok = n_ans = n_unans = 0
for g in GOLD:
    a = answer(g["q"], idx, k=3)["answer"]
    if g["fact"]:
        n_ans += 1; ok = g["fact"].lower() in a.lower(); right += ok
        if not ok: print(f"  MISS: {g['q'][:60]} -> {a.strip()[:80]!r}")
    else:
        n_unans += 1; refused_ok += "don't know" in a.lower()
print(f"answer contains the expected fact: {right}/{n_ans}")
print(f"refused when it should:            {refused_ok}/{n_unans}")
