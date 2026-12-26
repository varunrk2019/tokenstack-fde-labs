"""Step 1. Turn discovery notes into a checklist: what do we know, what's vague, what's missing, and what to ask next.
Discovery is the FDE's most important meeting; most failed pilots trace back to a gap here."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
CHECKLIST = [  # field, why it matters, the question to ask if missing or vague
    ("problem", "what pain are we removing", "What happens today, step by step, and where does it hurt?"),
    ("users", "who uses it, how many, which languages", "Who will use this every day, and in which languages?"),
    ("current_process", "the baseline we replace", "Can I sit with an agent for an hour and watch?"),
    ("volume", "sizes cost and load", "How many of these a day or month, and what's the peak?"),
    ("baseline_metrics", "without a baseline we can't prove value", "What are today's numbers, and where do they come from?"),
    ("data_sources", "where answers live", "Which systems hold the answer, and who owns each?"),
    ("data_access", "access takes weeks; start early", "How do we get read access to each system, and who approves it?"),
    ("success_metric", "what 'done' means, measurably", "What number, moving from what to what, makes this a success?"),
    ("constraints", "hard rules: residency, latency, languages", "What must never happen, and where must data stay?"),
    ("compliance", "which reviews we must pass", "Who runs your security and compliance review, and how long does it take?"),
    ("decision_maker", "who says yes to go live and to pay", "Who decides whether this goes to production, and who signs?"),
    ("budget", "the size of solution that fits", "Is there a budget line for this, and roughly what size?"),
    ("timeline", "the date that matters and why", "What happens on that date, and what's the smallest thing that must be live?"),
    ("integrations", "where the output must land", "Where does the answer need to end up: email, CRM, a screen?"),
]
VAGUE = ["faster", "better", "improve", "something", "some", "asap", "mentioned", "easy", "seamless", "robust"]

notes = json.load(open(os.path.join(HERE, "data", "discovery_notes.json")))
known, vague, missing = [], [], []
for field, why, q in CHECKLIST:
    v = notes.get(field, "").strip()
    if not v:
        missing.append((field, why, q))
    elif any(w in v.lower().split() or w in v.lower() for w in VAGUE) and not any(c.isdigit() for c in v):
        vague.append((field, v, q))
    else:
        known.append(field)
print(f"known {len(known)}/{len(CHECKLIST)}: {', '.join(known)}\n")
print("VAGUE (pin these down):")
for f, v, q in vague: print(f"  {f:16} '{v}'\n  {'':16} ask: {q}")
print("\nMISSING (ask next):")
for f, why, q in missing: print(f"  {f:16} ({why})\n  {'':16} ask: {q}")
score = (len(known) + 0.5 * len(vague)) / len(CHECKLIST)
print(f"\ncoverage {score:.0%}. Don't write a statement of work below about 85%: the gaps become your risks.")
