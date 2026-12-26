"""Writes 12 prior authorisation request letters and their correct outcomes."""
import json, os
D = os.path.dirname(os.path.abspath(__file__))
CASES = [  # id, dx, therapy, red flags, previous MRI, gold
    ("P-1001", "M54.16", "8 weeks", "none", "none", "approve"),
    ("P-1002", "M51.26", "10 weeks", "none", "none", "approve"),
    ("P-1003", "M54.16", "3 weeks", "none", "none", "need_info"),
    ("P-1004", "M54.50", "12 weeks", "none", "none", "refer"),
    ("P-1005", "M54.17", None, "suspected cauda equina", "none", "approve"),
    ("P-1006", "M51.26", "2 months", "none", "none", "approve"),
    ("P-1007", "M54.16", "8 weeks", "none", "2026-06-02, no new symptoms", "refer"),
    ("P-1008", "M54.16", "8 weeks", "none", "2025-03-14", "approve"),
    ("P-1009", "M51.27", "four weeks", "none", "none", "need_info"),
    ("P-1010", "M54.16", None, "none", "none", "need_info"),
    ("P-1011", "M54.50", "6 weeks", "history of cancer", "none", "approve"),
    ("P-1012", "M51.26", "7 weeks", "none", "2026-10-01, new leg weakness", "approve"),
]
os.makedirs(f"{D}/requests", exist_ok=True)
gold = {}
for pid, dx, th, rf, prev, g in CASES:
    therapy = f"Conservative therapy: physiotherapy and NSAIDs for {th} without improvement." if th else "Conservative therapy: not documented."
    letter = f"""City Spine Clinic, prior authorisation request
Date: 2026-12-14
Patient ID: {pid}
Requested procedure: MRI lumbar spine without contrast, CPT 72148
Diagnosis: ICD-10 {dx}
{therapy}
Red flags: {rf}
Previous lumbar MRI: {prev}
Requesting clinician: Dr. A. Example
"""
    open(f"{D}/requests/{pid}.txt", "w").write(letter); gold[pid] = g
json.dump(gold, open(f"{D}/gold.json", "w"), indent=1)
print(f"wrote {len(CASES)} letters")
