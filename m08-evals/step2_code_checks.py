"""Step 2. Code checks on two recorded runs (prompt v1 and v2). Cheap, exact and repeatable: run them on every change."""
from evals import golden, run, check, score

G = golden()
for name in ["v1", "v2"]:
    rows, s = score(name)
    print(f"{name}: category accuracy {s['category_acc']:.0%}, all facts present {s['facts_complete']:.0%}, "
          f"forbidden phrases {s['forbidden']}, PASS {s['pass_rate']:.0%} ({round(s['pass_rate'] * s['n'])}/{s['n']})")
print("\nFailures in v2, item by item:")
R2 = run("v2")
for gid, g in G.items():
    c = check(g, R2[gid])
    if not c["pass"]:
        why = []
        if not c["category_ok"]: why.append(f"category {R2[gid]['category']} (want {g['category']})")
        if not c["facts_ok"]: why.append(f"facts {c['facts']}")
        if c["forbidden"]: why.append(f"said {c['forbidden']}")
        print(f"   {gid}: {'; '.join(why)}")
print("\nCode checks can't judge tone or helpfulness. That's what a judge (step 3) and people are for.")
