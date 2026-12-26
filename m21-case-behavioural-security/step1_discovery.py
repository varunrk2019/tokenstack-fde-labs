"""Step 1: discovery role-play. The 'customer' answers only what you ask. Aim to cover all 8 areas in 10 questions.
  python3 step1_discovery.py support              # type your questions, blank line to finish
  python3 step1_discovery.py support --script my/questions.txt
Add --llm to have your local model reword the customer's replies so they sound less scripted."""
import sys, discovery as D
case = D.load(sys.argv[1] if len(sys.argv) > 1 else "support")
script = open(sys.argv[sys.argv.index("--script") + 1]).read().splitlines() if "--script" in sys.argv else None
print(f"CASE: {case['title']}\nCUSTOMER: {case['opening']}\n")
touched, n = [], 0
for q in (script if script is not None else iter(lambda: input("YOU: "), "")):
    q = q.strip()
    if not q: continue
    n += 1; hit, a = D.answer(case, q); touched += hit
    if "--llm" in sys.argv and hit:
        from common.llm import ask
        a = ask(f"Reword this as a busy customer would say it, one or two sentences, keep every number: {a}")
    if script is not None: print("YOU:", q)
    print("CUSTOMER:", a, "\n")
cov, missed, pct = D.coverage(touched)
print(f"questions asked: {n}   areas covered: {len(cov)}/8 ({pct}%)")
print("missed:", ", ".join(missed) or "none")
print("a strong first design for this case:", case["hint"])
