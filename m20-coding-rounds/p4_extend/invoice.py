"""PROBLEM 4 (25 min). Extend working code without breaking it.
This module totals an invoice. Add GST: each line has an optional gst_rate in percent, default 18. Allowed: 0, 5, 18 and 40, India's main rates since
22 September 2025 (the old 12% and 28% rates were removed; special rates like 3% for gold are out of scope here).
Any other rate, including an old 12, must raise ValueError.
total() must return a dict {"subtotal", "gst", "total"} in rupees rounded to 2 places, gst computed per line.
Keep the existing tests passing (they check subtotal through old_total()). Run: python3 -m pytest -q p4_extend"""


def line_amount(line):
    return line["qty"] * line["unit_price"] * (1 - line.get("discount", 0) / 100)


def old_total(lines):
    return round(sum(line_amount(l) for l in lines), 2)


def total(lines):
    raise NotImplementedError
