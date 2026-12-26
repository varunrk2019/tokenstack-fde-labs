"""BUG 1: detect a repeated tool call. Each call is a dict: {"id": ..., "name": ..., "args": {...}}."""
import json


def is_repeat(call, history, max_repeats=2):
    key = json.dumps(call, sort_keys=True)
    return sum(json.dumps(h, sort_keys=True) == key for h in history) >= max_repeats
