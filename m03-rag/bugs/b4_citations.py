"""BUG 4. The answer cited [wifi#1] although only vpn chunks were retrieved, and our check said 'valid'."""
import re


def invalid_citations(answer_text, retrieved_ids, all_index_ids):
    cites = re.findall(r"\[([a-z]+#\d+)\]", answer_text)
    return [c for c in cites if c not in all_index_ids]
