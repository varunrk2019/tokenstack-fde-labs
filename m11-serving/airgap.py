"""Helpers for packaging and checking artifacts for a network with no internet access."""
import hashlib, json, os


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""): h.update(block)
    return h.hexdigest()


def make_manifest(folder):
    files = sorted(os.path.relpath(os.path.join(d, f), folder) for d, _, fs in os.walk(folder) for f in fs if f != "MANIFEST.json")
    return {"files": [{"path": p, "bytes": os.path.getsize(os.path.join(folder, p)), "sha256": sha256(os.path.join(folder, p))} for p in files]}


def verify(folder, manifest):
    problems = []
    for e in manifest["files"]:
        p = os.path.join(folder, e["path"])
        if not os.path.exists(p): problems.append(f"missing {e['path']}")
        elif sha256(p) != e["sha256"]: problems.append(f"changed {e['path']}")
    return problems
