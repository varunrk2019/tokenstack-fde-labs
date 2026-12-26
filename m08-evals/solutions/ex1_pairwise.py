"""Exercise 1: pairwise judging with the order swapped. If the verdict flips when A and B swap places, the judge
is biased by position, not by quality. Count only verdicts that survive the swap."""
import _path
from evals import golden, run
from common.llm import ask_json

G, R1, R2 = golden(), run("v1"), run("v2")
P = """Compare two support replies to the same ticket. Which is better? A better reply mentions every required point
and promises nothing extra. Reply with JSON only: {{"winner": "A" | "B" | "tie"}}
Ticket: {t}
Must mention:
{m}
Reply A: {a}
Reply B: {b}"""
stable = flipped = 0; tally = {"v1": 0, "v2": 0, "tie": 0}
for gid in sorted(G)[:12]:
    g = G[gid]; m = "\n".join(f"- {x}" for x in g["must_include"])
    first = (ask_json(P.format(t=g["ticket"], m=m, a=R1[gid]["reply"], b=R2[gid]["reply"])) or {}).get("winner")
    second = (ask_json(P.format(t=g["ticket"], m=m, a=R2[gid]["reply"], b=R1[gid]["reply"])) or {}).get("winner")
    v_first = {"A": "v1", "B": "v2"}.get(first, "tie"); v_second = {"A": "v2", "B": "v1"}.get(second, "tie")
    if v_first == v_second:
        stable += 1; tally[v_first] += 1
    else:
        flipped += 1
print(f"12 pairs judged twice: {stable} stable, {flipped} flipped when swapped")
print(f"stable verdicts: v2 wins {tally['v2']}, v1 wins {tally['v1']}, ties {tally['tie']}")
print("Real models often favour whichever reply comes first. Swapping catches it; report the flip rate with the result.")
