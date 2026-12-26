"""Runs the same stages as .github/workflows/ci.yml, in order, and stops at the first failure."""
import json, os, py_compile, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))


def stage_lint():
    for f in ("app.py", "settings.py", "shop.py"):
        py_compile.compile(os.path.join(HERE, f), doraise=True)
    return True, "3 files compile"


def stage_unit():
    import settings
    try:
        settings.load({}); return False, "settings.load({}) should refuse to start"
    except SystemExit:
        pass
    s = settings.load({"LLM_BASE_URL": "x", "LLM_MODEL": "y", "LLM_API_KEY": "sk-secret-1234"})
    return ("secret" not in json.dumps(s.safe_dict())), "settings refuse missing values and mask keys"


def stage_eval(min_pass=1.0):
    from fastapi.testclient import TestClient
    from app import app
    c = TestClient(app)
    gold = json.load(open(os.path.join(HERE, "data", "golden.json")))
    passed, fails = 0, []
    for g in gold:
        reply = c.post("/chat", json={"message": g["message"], "customer_id": g["customer_id"]}).json()["reply"].lower()
        ok = all(m.lower() in reply for m in g["must"]) and not any(m.lower() in reply for m in g["must_not"])
        passed += ok
        if not ok: fails.append(f"{g['id']}: {reply[:60]}")
    rate = passed / len(gold)
    return rate >= min_pass, f"{passed}/{len(gold)} golden cases pass" + (f"; failing {fails}" if fails else "")


def stage_build():
    return True, "docker build -t shopkart-agent:$GIT_SHA .   (skipped locally; runs in CI)"


if __name__ == "__main__":
    for name, fn in [("lint", stage_lint), ("unit tests", stage_unit), ("eval gate", stage_eval), ("build image", stage_build)]:
        ok, msg = fn()
        print(f"{'PASS' if ok else 'FAIL'}  {name:12} {msg}")
        if not ok:
            print("pipeline stopped: nothing is built or deployed"); sys.exit(1)
    print("pipeline green: image can go to staging, then canary (step 6)")
