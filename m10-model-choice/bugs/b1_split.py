"""BUG 1: rows are split at random, so the same customer's tickets land in both train and validation."""
import random


def split(rows, valid_share=0.2, seed=3):
    rows = rows[:]; random.Random(seed).shuffle(rows)
    n = int(len(rows) * valid_share)
    return rows[n:], rows[:n]
