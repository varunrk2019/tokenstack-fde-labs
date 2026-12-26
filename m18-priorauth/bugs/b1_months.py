"""BUG 1: weeks of therapy from text like '8 weeks' or '2 months'."""
import re


def therapy_weeks(text):
    m = re.match(r"(\d+)\s+(week|month)s?", text)
    return int(m.group(1)) if m else None
