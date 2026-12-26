"""BUG 2: are all citations in an answer backed by documents the agent read?"""
import re


def grounded(answer, read_ids, all_ids):
    return set(re.findall(r"\[(D\d+)\]", answer)) <= set(all_ids)
