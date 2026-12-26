"""The prior authorisation pipeline: extract, retrieve policy, check criteria, recommend, draft, audit."""
import datetime as dt, json, os, re
from pydantic import BaseModel, field_validator
from common.llm import chat

HERE = os.path.dirname(os.path.abspath(__file__))
TODAY = dt.date(2026, 12, 14)
NUM = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10, "twelve": 12}
COVERED = {"M54.16", "M54.17", "M51.26", "M51.27"}


class Request(BaseModel):
    patient_id: str
    procedure_code: str
    diagnosis_code: str
    conservative_therapy: str | None = None
    red_flags: str | None = None
    previous_mri: str | None = None

    @field_validator("patient_id")
    @classmethod
    def pid(cls, v):
        if not re.fullmatch(r"P-\d{4}", v): raise ValueError("patient id must look like P-1234")
        return v


def extract(letter):
    msg = chat([{"role": "user", "content": "Extract the prior authorization fields as JSON: patient_id, procedure_code, diagnosis_code, "
                                           "conservative_therapy, red_flags, previous_mri. Use null when absent.\nLetter:\n" + letter}], json_mode=True)
    return Request(**json.loads(msg.content))


def therapy_weeks(text):
    """'8 weeks' -> 8, 'four weeks' -> 4, '2 months' -> 8.7. None if not documented."""
    if not text: return None
    m = re.match(r"(\w+)\s+(week|month)s?", text.strip().lower())
    if not m: return None
    n = int(m.group(1)) if m.group(1).isdigit() else NUM.get(m.group(1))
    if n is None: return None
    return round(n * 52 / 12, 1) if m.group(2) == "month" else n


def policy_clauses():
    return dict(re.findall(r"\[(P\d)\]\s*(.+)", open(os.path.join(HERE, "data", "policy.md")).read()))


def criteria(r):
    """Each check returns (name, passed or None for 'not documented', evidence)."""
    flags = (r.red_flags or "none").lower()
    red = flags not in ("none", "no", "")
    weeks = therapy_weeks(r.conservative_therapy)
    prev = (r.previous_mri or "none").lower()
    recent = False
    if prev != "none":
        d = re.search(r"(\d{4}-\d{2}-\d{2})", prev)
        if d: recent = (TODAY - dt.date.fromisoformat(d.group(1))).days <= 365
    new_sx = "new" in prev or "worse" in prev
    return [
        ("P1 covered diagnosis", True if (r.diagnosis_code in COVERED or red) else False, f"ICD-10 {r.diagnosis_code}"),
        ("P2 six weeks of conservative therapy", True if red else (None if weeks is None else weeks >= 6), f"{r.conservative_therapy or 'not documented'}"),
        ("P3 red flag", red, flags),
        ("P4 no recent repeat MRI", (not recent) or new_sx, prev),
    ]


def recommend(checks):
    """approve, need_info (missing documents) or refer (a clinician decides). Never deny automatically."""
    status = {n.split()[0]: ok for n, ok, _ in checks}
    if status["P1"] is False or status["P4"] is False: return "refer"
    if status["P2"] is None or status["P2"] is False and not status["P3"]: return "need_info"
    return "approve"


def missing_items(checks):
    out = []
    for n, ok, ev in checks:
        if n.startswith("P2") and ok is not True:
            out.append("clinical notes showing at least 6 weeks of physiotherapy or supervised exercise, with dates")
    return out
