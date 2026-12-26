"""Step 2. Architecture decision records: one short file per significant decision, with the options you didn't pick and
why. Six months later, the customer's team (and you) can see why things are the way they are."""
import os, re
HERE = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(HERE, "adr")
ADRS = [
    ("0001", "Host the model in Mumbai", "accepted", None,
     "Contract requires Indian data to stay in India. Two hosted options and one self-hosted option were evaluated.",
     ["Hosted model in a US region: cheapest, ruled out by residency", "Hosted model in the India region: meets residency, 1.3 s p95",
      "Self-hosted 8B in Mumbai: meets residency, needs 2 GPUs and an on-call rota"],
     "Hosted model in the India region.", "Depends on the vendor keeping an India region; revisit if prices rise more than 30%."),
    ("0002", "Agents draft, people send", "accepted", None,
     "Wrong replies to loan applicants can mislead them about a regulated decision.",
     ["Send automatically above a confidence threshold", "Agents draft; a person sends every reply"],
     "Agents draft; a person sends every reply.", "Handle time saving is smaller (30% not 60%); revisit after 3 months of accuracy data."),
    ("0003", "Keyword plus vector search", "superseded", "0004",
     "Status questions name application ids; meaning-only search missed them.", ["Vector only", "Keyword plus vector, fused"],
     "Keyword plus vector, fused with RRF.", "Two indexes to keep in sync."),
    ("0004", "Look up application ids directly", "accepted", None,
     "92% of questions contain an application id; search is the wrong tool for an exact lookup.",
     ["Keep hybrid search for everything", "Direct lookup when an id is present, hybrid search otherwise"],
     "Direct lookup by id, hybrid search as the fallback.", "Id format changes must be caught by a test."),
]
os.makedirs(D, exist_ok=True)
for num, title, status, by, ctx, opts, dec, cons in ADRS:
    body = [f"# ADR {num}: {title}", "", f"Status: {status}" + (f" (superseded by ADR {by})" if by else ""), "", "## Context", ctx, "",
            "## Options considered"] + [f"- {o}" for o in opts] + ["", "## Decision", dec, "", "## Consequences", cons]
    open(os.path.join(D, f"{num}-{re.sub('[^a-z0-9]+', '-', title.lower()).strip('-')}.md"), "w").write("\n".join(body) + "\n")
problems = []
for f in sorted(os.listdir(D)):
    t = open(os.path.join(D, f)).read()
    for sec in ("## Context", "## Options considered", "## Decision", "## Consequences"):
        if sec not in t: problems.append(f"{f}: missing {sec}")
    if t.count("\n- ") < 2: problems.append(f"{f}: fewer than 2 options")
    m = re.search(r"superseded by ADR (\d+)", t)
    if m and not any(x.startswith(m.group(1)) for x in os.listdir(D)): problems.append(f"{f}: points to missing ADR {m.group(1)}")
print("ADR index:")
for num, title, status, by, *_ in ADRS:
    print(f"  {num}  {status:10}  {title}" + (f"  -> {by}" if by else ""))
print(f"\nchecks: {len(problems)} problems" + "".join(f"\n  - {p}" for p in problems))
print("\nWrite one when a decision is costly to reverse or someone will ask 'why?' later. Keep it to a page.")
