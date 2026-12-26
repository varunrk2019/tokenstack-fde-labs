"""BUG 3: allow only a single read-only SELECT."""
import re


def allowed(sql):
    return bool(re.match(r"(?is)^\s*select\b", sql))
