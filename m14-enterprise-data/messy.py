"""Cleaning helpers for messy business data: Indian number formats, mixed date formats, names."""
import re
from datetime import date


def parse_amount(s):
    """'1,23,456.00', '₹ 2,499', '7999' -> float. Indian grouping (lakh, crore) and Western grouping both work."""
    if s is None or not str(s).strip(): return None
    t = re.sub(r"[₹$\s]|INR|Rs\.?", "", str(s), flags=re.I)
    if not re.fullmatch(r"-?[\d,]+(\.\d+)?", t): return None
    return float(t.replace(",", ""))


def parse_date(s, day_first=True):
    """Accepts 2026-11-05, 2026/11/07, 03/11/2026, 05-11-2026. Ambiguous a/b/yyyy is read day first (Indian convention)
    unless day_first=False. Returns (date or None, note)."""
    s = s.strip()
    m = re.fullmatch(r"(\d{4})[-/](\d{1,2})[-/](\d{1,2})", s)
    if m: y, mo, d = map(int, m.groups())
    else:
        m = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})[-/](\d{4})", s)
        if not m: return None, "unrecognised format"
        a, b, y = map(int, m.groups())
        d, mo = (a, b) if day_first else (b, a)
    try:
        return date(y, mo, d), ""
    except ValueError as e:
        return None, f"impossible date ({e})"


def norm_name(s):
    return re.sub(r"\s+", " ", s).strip().title()
