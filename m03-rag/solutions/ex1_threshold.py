"""Exercise 1 solution: choose a min_score threshold from data, not by guessing.
Prints the top-1 score for answerable and unanswerable questions."""
import _path, json, os
from rag import Index, make_chunks
GOLD = json.load(open(os.path.join(os.path.dirname(_path.__file__), "..", "data", "golden.json")))
idx = Index(make_chunks())
extra = ["What is the parental leave policy?", "How do I book a meeting room?", "What is the canteen menu today?"]
print("answerable questions, top-1 score:")
for g in GOLD:
    if g["docs"]:
        h = idx.search(g["q"], 1)[0]
        print(f"  {h['score']:.3f}  {'OK ' if h['doc'] in g['docs'] else 'BAD'} {g['q'][:60]}")
print("unanswerable questions, top-1 score:")
for q in extra:
    print(f"  {idx.search(q, 1)[0]['score']:.3f}  {q}")
print("Pick a threshold between the two groups; if they overlap, add a 'not sure' path instead of a hard cut.")
