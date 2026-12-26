"""BUG 2: every phone number becomes the same placeholder, so the reply can't be filled back in correctly."""
import re
PHONE = re.compile(r"(?<!\d)[6-9]\d{9}(?!\d)")


def mask_phones(text):
    mapping = {}
    def rep(m):
        mapping["<PHONE>"] = m.group(0)
        return "<PHONE>"
    return PHONE.sub(rep, text), mapping


def unmask(text, mapping):
    for ph, val in mapping.items():
        text = text.replace(ph, val)
    return text
