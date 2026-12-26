"""Step 3: behavioural stories. Write YOUR OWN stories in my/stories.md using the template (### Situation, ### Task,
### Action, ### Result under each '## title'). Do not borrow anyone else's work. Then run
  python3 step3_star.py my/stories.md
It checks: all four parts present, spoken length (aim 60 to 120 seconds at 150 words a minute), how often you say
"I" vs "we" in the Action part (interviewers want your part), and whether the Result has a number or a clear outcome."""
import os, re, sys
from step2_pushback import spoken_seconds
HERE = os.path.dirname(os.path.abspath(__file__))
PARTS = ["situation", "task", "action", "result"]


def stories(text):
    out = {}
    for block in re.split(r"^##\s+", text, flags=re.M)[1:]:
        title, _, body = block.partition("\n")
        secs = re.split(r"^###\s+(\w+)\s*$", body, flags=re.M)
        out[title.strip()] = {secs[i].lower(): secs[i + 1].strip() for i in range(1, len(secs) - 1, 2)}
    return out


def check(story):
    words = " ".join(story.get(p, "") for p in PARTS)
    act = story.get("action", "").lower()
    i_count = len(re.findall(r"\bi\b|\bi'(?:m|ve|d)\b|\bmy\b", act)); we_count = len(re.findall(r"\bwe\b|\bour\b|\bus\b", act))
    res = story.get("result", "")
    return {"missing": [p for p in PARTS if not story.get(p)], "seconds": spoken_seconds(words),
            "i_share": round(i_count / (i_count + we_count), 2) if i_count + we_count else 0.0,
            "result_has_number": bool(re.search(r"\d", res))}


if __name__ == "__main__":
    for title, s in stories(open(sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "my", "stories.md")).read()).items():
        c = check(s); flags = []
        if c["missing"]: flags.append("missing " + ", ".join(c["missing"]))
        if not 60 <= c["seconds"] <= 120: flags.append(f"{c['seconds']} s spoken (aim 60-120)")
        if c["i_share"] < 0.6: flags.append(f"'I' share in Action is {c['i_share']} (aim 0.6+, say your own part)")
        if not c["result_has_number"]: flags.append("Result has no number: add one you can back up, or say plainly what changed")
        print(f"{title}: " + ("ok" if not flags else "; ".join(flags)))
