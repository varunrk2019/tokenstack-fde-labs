"""BUG 1. Questions about the LAST section of long documents never find anything."""


def chunk_fixed(text, size=300, overlap=50):
    out, start = [], 0
    while start + size <= len(text):
        out.append(text[start:start + size])
        start += size - overlap
    return out
