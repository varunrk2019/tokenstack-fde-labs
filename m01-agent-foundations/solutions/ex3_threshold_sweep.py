"""Exercise 3 solution: move the qualification threshold and watch precision and recall trade off.
No model calls: it re-uses the scores saved in project/decisions.jsonl (run project.qualify first)."""
import _path, csv, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
labels = {r["id"]: r["qualified"] for r in csv.DictReader(open(os.path.join(ROOT, "data", "labels.csv")))}
dec = [json.loads(l) for l in open(os.path.join(ROOT, "project", "decisions.jsonl"))]
print("threshold  sent-to-reps  precision  recall")
for th in range(30, 101, 10):
    pred = {d["id"]: ("yes" if d["score"] >= th and d["route"] not in ("duplicate", "drop", "support", "needs_human") else "no") for d in dec}
    tp = sum(pred[i] == "yes" and labels[i] == "yes" for i in pred)
    fp = sum(pred[i] == "yes" and labels[i] == "no" for i in pred)
    fn = sum(pred[i] == "no" and labels[i] == "yes" for i in pred)
    p = tp / (tp + fp) if tp + fp else 0
    r = tp / (tp + fn) if tp + fn else 0
    print(f"{th:>9}  {tp+fp:>12}  {p:>9.0%}  {r:>6.0%}")
