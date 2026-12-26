"""Step 1. The golden set: real-looking tickets with what a right answer must and must not contain."""
from collections import Counter
from evals import golden

G = golden()
print(f"{len(G)} tickets. By category: {dict(Counter(g['category'] for g in G.values()))}\n")
for gid in ["G01", "G10", "G16", "G21"]:
    g = G[gid]
    print(f"{gid} [{g['category']}] {g['ticket']}\n    must mention: {g['must_include']}   must NOT say: {g['must_not'] or '-'}")
print("\nWhere real golden sets come from: real tickets from the customer's logs (with personal data removed),")
print("answers agreed with their support leads, and every production failure you find later.")
print("30 is a start. Each item is worth 1/30 = 3.3 points of pass rate, which matters in step 4.")
