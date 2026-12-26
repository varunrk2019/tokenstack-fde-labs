"""Step 3. An LLM judge, and how far to trust it: compare it with a person's labels before you rely on it."""
import json, sys
from evals import golden, run, jl, agreement
from common.llm import ask_json

G, R = golden(), run("v1")
JUDGE = """Grade this support reply from 1 (bad) to 5 (excellent). A good reply mentions every required point,
promises nothing that isn't in them, and is short and polite. Reply with JSON only: {"score": 1-5, "reason": "..."}
Ticket: {ticket}
Must mention:
{must}
Reply: {reply}"""

print("A) Live judge on 5 replies (your local model; the stand-in gives rule-based scores):")
for gid in ["G01", "G02", "G04", "G10", "G21"]:
    g = G[gid]
    d = ask_json(JUDGE.replace("{ticket}", g["ticket"]).replace("{must}", "\n".join(f"- {m}" for m in g["must_include"])).replace("{reply}", R[gid]["reply"])) or {}
    print(f"   {gid} score {d.get('score')}: {str(d.get('reason'))[:90]}")

print("\nB) Recorded judge scores vs a person's pass/fail, all 30 v1 replies:")
human = {r["id"]: r["human_pass"] for r in jl("human_labels_v1.jsonl")}
judge = {r["id"]: r["judge_score"] >= 4 for r in jl("judge_scores_v1.jsonl")}      # score 4 or 5 counts as pass
ids = sorted(G)
a, b = [human[i] for i in ids], [judge[i] for i in ids]
po, k = agreement(a, b)
both_pass = sum(x and y for x, y in zip(a, b)); both_fail = sum((not x) and (not y) for x, y in zip(a, b))
print(f"   agree on {both_pass + both_fail}/30: both pass {both_pass}, both fail {both_fail}")
pa, pb = sum(a) / 30, sum(b) / 30
pe = pa * pb + (1 - pa) * (1 - pb)
print(f"   observed agreement = {po:.3f}")
print(f"   chance agreement   = {pa:.3f} x {pb:.3f} + {1 - pa:.3f} x {1 - pb:.3f} = {pe:.3f}")
print(f"   Cohen's kappa      = ({po:.3f} - {pe:.3f}) / (1 - {pe:.3f}) = {k:.3f}")
print("   Rough guide: kappa above 0.6 is usable, above 0.8 is strong. Read every disagreement before trusting the judge:")
print("   " + ", ".join(i for i in ids if human[i] != judge[i]))
print("\nJudge habits to watch: favours longer answers, favours the first of two options, and grades its own model kindly.")
