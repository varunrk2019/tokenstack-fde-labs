"""BUG 4: check bundle files against the manifest before installing them."""
import os


def verify(folder, manifest):
    problems = []
    for e in manifest["files"]:
        p = os.path.join(folder, e["path"])
        if not os.path.exists(p): problems.append(f"missing {e['path']}")
        elif os.path.getsize(p) != e["bytes"]: problems.append(f"changed {e['path']}")
    return problems
