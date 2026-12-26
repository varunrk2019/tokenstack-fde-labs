RATES = {0, 5, 18, 40}       # India's main GST rates since 22 Sep 2025


def line_amount(line):
    return line["qty"] * line["unit_price"] * (1 - line.get("discount", 0) / 100)


def old_total(lines):
    return round(sum(line_amount(l) for l in lines), 2)


def total(lines):
    sub = gst = 0.0
    for l in lines:
        rate = l.get("gst_rate", 18)
        if rate not in RATES: raise ValueError(f"GST rate {rate} is not one of {sorted(RATES)}")
        a = line_amount(l); sub += a; gst += a * rate / 100
    return {"subtotal": round(sub, 2), "gst": round(gst, 2), "total": round(sub + gst, 2)}
