"""PROBLEM 5 (20 min). Debugging. This parses request logs and reports p95 latency and the error rate per endpoint.
The tests fail. Find and fix the bugs (there are three). Run: python3 -m pytest -q p5_debug
Log line: '2026-12-20T10:00:01Z GET /orders 200 123ms'"""
import math


def parse(line):
    ts, method, path, status, ms = line.split()
    return {"path": path, "status": int(status), "ms": int(ms[:-1])}


def p95(values):
    v = sorted(values)
    return v[int(0.95 * len(v))]


def report(lines):
    out = {}
    for ln in lines:
        r = parse(ln)
        e = out.setdefault(r["path"], {"ms": [], "errors": 0, "n": 0})
        e["ms"].append(r["ms"]); e["n"] += 1
        if r["status"] > 500: e["errors"] += 1
    return {p: {"p95_ms": p95(e["ms"]), "error_rate": e["errors"] / e["n"]} for p, e in out.items()}
