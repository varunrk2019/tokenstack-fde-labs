"""BUG 3: LoRA adapter set-up. Both A and B start random."""
import numpy as np


def init_lora(d_in, d_out, rank, seed=1):
    r = np.random.default_rng(seed)
    A = r.normal(0, 0.05, (d_in, rank))
    B = r.normal(0, 0.05, (rank, d_out))
    return A, B
