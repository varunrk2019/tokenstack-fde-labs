"""Shared evaluation code: load data, code checks, agreement statistics, bootstrap, and a tiny tracer."""
import json, os, random, time, functools, contextlib

HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(HERE, "data")


def jl(path):
    return [json.loads(l) for l in open(os.path.join(D, path)) if l.strip()]


def golden():
    return {g["id"]: g for g in jl("golden.jsonl")}


def run(name):
    return {r["id"]: r for r in jl(f"runs/{name}.jsonl")}


# ------------------------------------------------------------ code checks (cheap, exact, run on every change)
MAX_WORDS = 80


def check(g, o):
    text = o["reply"].lower()
    found = [x for x in g["must_include"] if x.lower() in text]
    bad = [x for x in g["must_not"] if x.lower() in text]
    res = {"category_ok": o["category"] == g["category"],
           "facts": f"{len(found)}/{len(g['must_include'])}",
           "facts_ok": len(found) == len(g["must_include"]),
           "forbidden": bad,
           "length_ok": len(text.split()) <= MAX_WORDS}
    res["pass"] = res["category_ok"] and res["facts_ok"] and not bad and res["length_ok"]
    return res


def score(name):
    G, R = golden(), run(name)
    rows = {i: check(G[i], R[i]) for i in G}
    n = len(rows)
    return rows, {"category_acc": sum(r["category_ok"] for r in rows.values()) / n,
                  "facts_complete": sum(r["facts_ok"] for r in rows.values()) / n,
                  "forbidden": sum(len(r["forbidden"]) for r in rows.values()),
                  "pass_rate": sum(r["pass"] for r in rows.values()) / n, "n": n}


# ------------------------------------------------------------ agreement between two graders
def agreement(a, b):
    """a, b: lists of booleans. Returns (raw agreement, Cohen's kappa).
    kappa = (observed - expected) / (1 - expected), where expected is the agreement you'd get by chance."""
    n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pa, pb = sum(a) / n, sum(b) / n
    pe = pa * pb + (1 - pa) * (1 - pb)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


# ------------------------------------------------------------ is the difference real?
def paired_bootstrap(a, b, n_boot=5000, seed=0):
    """a, b: per-item 1/0 results for two systems on the SAME items. Returns (mean diff, 2.5%, 97.5%)."""
    rnd = random.Random(seed)
    diffs = [y - x for x, y in zip(a, b)]
    n = len(diffs)
    boots = sorted(sum(diffs[rnd.randrange(n)] for _ in range(n)) / n for _ in range(n_boot))
    return sum(diffs) / n, boots[int(0.025 * n_boot)], boots[int(0.975 * n_boot)]


# ------------------------------------------------------------ a tiny tracer (what Langfuse / LangSmith / OpenTelemetry give you)
TRACE = []
_stack = []


@contextlib.contextmanager
def span(name, **attrs):
    rec = {"name": name, "parent": _stack[-1]["id"] if _stack else None, "id": len(TRACE) + 1, "attrs": dict(attrs), "start": time.time()}
    TRACE.append(rec); _stack.append(rec)
    try:
        yield rec
        rec["status"] = "ok"
    except Exception as e:
        rec["status"] = f"error: {e}"
        raise
    finally:
        rec["ms"] = round((time.time() - rec["start"]) * 1000, 1)
        _stack.pop()


def percentile(xs, p):
    xs = sorted(xs)
    if not xs:
        return 0
    k = (len(xs) - 1) * p / 100
    lo, hi = int(k), min(int(k) + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)
