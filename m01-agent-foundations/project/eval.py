"""Score the qualifier against hand-labelled answers. This is the habit interviewers look for."""
import csv, json, os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
labels = {r["id"]: r for r in csv.DictReader(open(os.path.join(ROOT, "data", "labels.csv")))}
dec = [json.loads(l) for l in open(os.path.join(ROOT, "project", "decisions.jsonl"))]

q_ok = sum(d["qualified"] == labels[d["id"]]["qualified"] for d in dec)
r_ok = sum(d["route"] == labels[d["id"]]["route"] for d in dec)
n = len(dec)
tp = sum(d["qualified"] == "yes" and labels[d["id"]]["qualified"] == "yes" for d in dec)
fp = sum(d["qualified"] == "yes" and labels[d["id"]]["qualified"] == "no" for d in dec)
fn = sum(d["qualified"] == "no" and labels[d["id"]]["qualified"] == "yes" for d in dec)
print(f"qualified correct: {q_ok}/{n} = {q_ok/n:.0%}")
print(f"route correct:     {r_ok}/{n} = {r_ok/n:.0%}")
print(f"precision (of leads we sent to reps, how many were right): {tp}/{tp+fp}" + (f" = {tp/(tp+fp):.0%}" if tp + fp else ""))
print(f"recall (of truly good leads, how many we caught):          {tp}/{tp+fn}" + (f" = {tp/(tp+fn):.0%}" if tp + fn else ""))
for d in dec:
    L = labels[d["id"]]
    if d["qualified"] != L["qualified"] or d["route"] != L["route"]:
        print(f"  MISS {d['id']}: got {d['qualified']}/{d['route']}, expected {L['qualified']}/{L['route']}")
        print(f"       trail: {d['trail'][-2:]}")
