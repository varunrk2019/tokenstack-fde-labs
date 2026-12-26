"""BUG 1: loudness uses the plain average of the samples. Sound waves go up and down, so the average is near 0."""
import numpy as np


def frame_db(a, sr=16000, ms=20):
    n = int(sr * ms / 1000)
    frames = a[: len(a) // n * n].reshape(-1, n)
    level = np.abs(frames.mean(axis=1))
    return 20 * np.log10(level + 1e-10)
