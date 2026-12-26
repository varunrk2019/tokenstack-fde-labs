"""BUG 4: int8 quantization of one row of weights."""
import numpy as np


def quantize_row(w):
    scale = np.abs(w).mean() / 127
    q = np.clip(np.round(w / scale), -127, 127)
    return q * scale, scale
