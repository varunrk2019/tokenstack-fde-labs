"""Step 3. Quantization by hand: store weights as 8-bit or 4-bit integers plus one scale per row, then check what it costs in accuracy."""
import numpy as np
from nn import base_model, load, accuracy, featurize


def quantize(W, bits, per_row=True):
    qmax = 2 ** (bits - 1) - 1                                  # 127 for int8, 7 for int4
    absmax = np.abs(W).max(axis=1, keepdims=True) if per_row else np.abs(W).max()
    scale = absmax / qmax
    q = np.clip(np.round(W / scale), -qmax, qmax)
    return q * scale, scale


base = base_model()
en, hi = load("english_test.jsonl"), load("hinglish_test.jsonl")
hx = featurize([r["text"] for r in hi]); p0 = base.forward(hx)[1]
print(f"{'version':22} {'bytes for W1':>12} {'mean |error|':>12} {'English acc':>11} {'Hinglish acc':>12} {'answers changed':>15}")
print(f"{'fp32 (original)':22} {base.W1.size * 4:>12,} {0:>12.5f} {accuracy(base, en):>11.3f} {accuracy(base, hi):>12.3f} {0:>15}")
for bits, per_row in [(8, True), (4, True), (4, False), (2, True), (2, False)]:
    m = base.copy()
    Wq, _ = quantize(base.W1, bits, per_row)
    m.W1 = Wq.astype(np.float32)
    err = np.abs(Wq - base.W1).mean()
    label = f"int{bits} {'per row' if per_row else 'one scale'}"
    changed = int((m.forward(hx)[1].argmax(1) != p0.argmax(1)).sum())
    print(f"{label:22} {int(base.W1.size * bits / 8):>12,} {err:>12.5f} {accuracy(m, en):>11.3f} {accuracy(m, hi):>12.3f} {changed:>11} of {len(hi)}")
row = base.W1[0, :6]
q, s = quantize(base.W1[:1], 8)
print(f"\nWorked, first 6 weights of row 0: {np.round(row, 4)}")
print(f"   scale = max |w| in the row / 127 = {s[0, 0]:.6f};  stored ints = {np.round(row / s[0, 0]).astype(int)}")
print(f"   rebuilt = ints x scale = {np.round(q[0, :6], 4)}")
print("\nEasy English tickets survive even 2-bit; the uncertain Hinglish ones are where answers start to flip.")
print("Always measure quantized models on your hardest eval cases, not the easy ones.")
print("One scale for a whole matrix lets a few large weights stretch the scale, so small weights round to 0.")
print("Real 4-bit formats (GPTQ, AWQ, GGUF Q4_K_M) use small groups of weights per scale for this reason.")
