"""Score yourself: runs each problem's tests and prints passed/total with the time budget.
  python3 run_round.py                # your code
  python3 run_round.py --solutions    # the reference solutions (to check the tests themselves)"""
import os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__))
P = [("p1_rate_limit", "limiter.py", "p1_limiter.py", 20), ("p2_api", "app.py", "p2_app.py", 30), ("p3_sql", "queries.py", "p3_queries.py", 25),
     ("p4_extend", "invoice.py", "p4_invoice.py", 25), ("p5_debug", "latency.py", "p5_latency.py", 20), ("p6_review", "ai_wrote_this.py", "p6_batch.py", 20)]
use_sol = "--solutions" in sys.argv
total_pass = total_n = 0
for d, target, sol, mins in P:
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copytree(os.path.join(HERE, d), os.path.join(tmp, d))
        if use_sol: shutil.copy(os.path.join(HERE, "solutions", sol), os.path.join(tmp, d, target))
        r = subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", d], cwd=tmp, capture_output=True, text=True)
        out = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else r.stderr[-200:]
        passed = int(out.split(" passed")[0].split()[-1]) if " passed" in out else 0
        failed = int(out.split(" failed")[0].split()[-1]) if " failed" in out else 0
        total_pass += passed; total_n += passed + failed
        print(f"{d:15} {mins:3} min   {passed}/{passed + failed} tests")
print(f"\nscore {total_pass}/{total_n}" + ("   (reference solutions)" if use_sol else ""))
