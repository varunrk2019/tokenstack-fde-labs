import math


def parse(line):
    ts, method, path, status, ms = line.split()
    return {"path": path, "status": int(status), "ms": int(ms[:-2])}          # bug 1: strip 'ms', two characters


def p95(values):
    v = sorted(values)
    return v[max(0, math.ceil(0.95 * len(v)) - 1)]                           # bug 2: nearest rank, 1-based


def report(lines):
    out = {}
    for ln in lines:
        r = parse(ln)
        e = out.setdefault(r["path"], {"ms": [], "errors": 0, "n": 0})
        e["ms"].append(r["ms"]); e["n"] += 1
        if r["status"] >= 500: e["errors"] += 1                                # bug 3: 500 is an error
    return {p: {"p95_ms": p95(e["ms"]), "error_rate": e["errors"] / e["n"]} for p, e in out.items()}
