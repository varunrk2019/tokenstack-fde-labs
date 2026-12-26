"""Run: uv run python bugs/check_bugs.py   (no model needed)
Each test FAILS until you fix the bug in that file. Read the symptom at the top of each file first."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import b1_calculator, b2_dedupe, b3_metrics, b4_trim


def t1():
    return b1_calculator.calculator("950 * 100 / 2600").startswith("36.5")


def t2():
    leads = [{"id": "L01", "name": "Asha Menon", "company": "Northwind Logistics", "email": "asha@northwind.example"},
             {"id": "L10", "name": "Asha Menon", "company": "Northwind Logistics", "email": "asha.menon@northwind.example"}]
    return b2_dedupe.find_duplicates(leads) == {"L10": "L01"}


def t3():
    labels = {"a": "yes", "b": "yes", "c": "no", "d": "no", "e": "no"}
    pred = {"a": "yes", "b": "no", "c": "yes", "d": "yes", "e": "no"}   # 1 TP, 2 FP, 1 FN
    p, r = b3_metrics.precision_recall(pred, labels)
    return abs(p - 1 / 3) < 1e-9 and abs(r - 1 / 2) < 1e-9


def t4():
    msgs = [{"role": "system", "content": "Answer in one sentence."}] + [{"role": "user", "content": "x" * 200} for _ in range(5)]
    out = b4_trim.trim(list(msgs))
    return out[0]["role"] == "system" and sum(len(m["content"]) for m in out) <= 600 + len(msgs[0]["content"])


for name, t in [("bug 1 calculator", t1), ("bug 2 duplicate leads", t2), ("bug 3 precision/recall", t3), ("bug 4 memory trimming", t4)]:
    try:
        ok = t()
    except Exception as e:
        ok = False
    print(f"{'PASS' if ok else 'FAIL'}  {name}")
