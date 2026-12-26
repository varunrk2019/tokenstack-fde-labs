"""Step 4: security round. Read data/design.md, then list the threats you see in my/threats.md, one per line
starting with '- '. Then run  python3 step4_threats.py my/threats.md
The key has 10 threats. Interviewers expect you to find most of them and to rank the top three by harm."""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
KEY = json.load(open(os.path.join(HERE, "data", "threats_key.json")))


def score(lines):
    found = {}
    for t in KEY:
        for ln in lines:
            if any(k in ln.lower() for k in t["keys"]): found[t["id"]] = ln; break
    return found


if __name__ == "__main__":
    lines = [l[2:].strip() for l in open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "my", "threats.md")) if l.startswith("- ")]
    found = score(lines)
    print(f"found {len(found)}/{len(KEY)}\n")
    for t in KEY:
        print(("FOUND  " if t["id"] in found else "MISSED ") + f"{t['id']:15} fix: {t['fix']}")
