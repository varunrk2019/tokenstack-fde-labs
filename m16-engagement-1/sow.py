"""Render and check a statement of work."""
import re

VAGUE = ["robust", "seamless", "as needed", "best effort", "etc", "user-friendly", "fast", "scalable", "world-class", "and so on"]


def render(s):
    out = [f"# Statement of work: {s['title']}", "", "## Goal", s["goal"], "", "## In scope"]
    out += [f"- {x}" for x in s["in_scope"]] + ["", "## Out of scope"] + [f"- {x}" for x in s["out_scope"]]
    out += ["", "## Deliverables and acceptance"] + [f"- {d}: accepted when {a}" for d, a in s["deliverables"]]
    out += ["", "## Customer provides"] + [f"- {x}" for x in s["dependencies"]]
    out += ["", "## Assumptions"] + [f"- {x}" for x in s["assumptions"]]
    out += ["", "## Timeline and price", s["timeline"], s["price"], "", "## Changes", s["change_control"]]
    return "\n".join(out)


def lint(s, text):
    issues = []
    for w in VAGUE:
        if re.search(rf"\b{re.escape(w)}\b", text, re.I): issues.append(f"vague word: '{w}'")
    for d, a in s["deliverables"]:
        if not re.search(r"\d", a): issues.append(f"acceptance for '{d}' has no number")
    if not s["out_scope"]: issues.append("no out-of-scope list")
    if not s["dependencies"]: issues.append("nothing the customer must provide")
    if "change" not in s["change_control"].lower(): issues.append("no change process")
    return issues
