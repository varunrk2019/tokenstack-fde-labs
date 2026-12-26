"""BUG 1. With large scores the probabilities come out as nan, and sampling crashes."""
import numpy as np


def softmax(logits, temperature=1.0):
    z = np.array(logits, dtype=float) / temperature
    e = np.exp(z)
    return e / e.sum()
