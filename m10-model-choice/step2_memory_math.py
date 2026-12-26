"""Step 2. Will the model fit? GPU (or Mac) memory = weights + KV cache + some overhead. Worked for Llama 3 8B and 70B."""
GiB = 1024 ** 3
MODELS = {  # published architecture numbers
    "Llama 3 8B": dict(params=8.03e9, layers=32, kv_heads=8, head_dim=128),
    "Llama 3 70B": dict(params=70.6e9, layers=80, kv_heads=8, head_dim=128),
}
BYTES = {"fp16": 2, "int8": 1, "int4": 0.5}

for name, m in MODELS.items():
    print(f"== {name}")
    for q, b in BYTES.items():
        print(f"   weights {q:5}: {m['params']:.3g} x {b} bytes = {m['params'] * b / GiB:5.1f} GiB")
    kv = 2 * m["layers"] * m["kv_heads"] * m["head_dim"] * 2          # K and V, per layer, fp16
    print(f"   KV cache per token = 2 (K and V) x {m['layers']} layers x {m['kv_heads']} KV heads x {m['head_dim']} x 2 bytes = {kv:,} bytes = {kv // 1024} KiB")
    for ctx, users in [(8_192, 1), (8_192, 16)]:
        print(f"   {users:>2} user(s) x {ctx:,} tokens of context: {kv * ctx * users / GiB:5.1f} GiB")
    print()
w8 = 8.03e9 * 2 / GiB; kv16 = 131_072 * 8_192 * 16 / GiB
print(f"8B in fp16 for 16 users at 8k context: {w8:.1f} + {kv16:.1f} = {w8 + kv16:.1f} GiB, plus ~10% overhead. A 24 GB GPU can't hold it.")
w4 = 8.03e9 * 0.5 / GiB
print(f"Same in int4: {w4:.1f} + {kv16:.1f} = {w4 + kv16:.1f} GiB. Just fits on a 24 GB card (22.4 GiB), if quality holds (step 3).")
print("\nOn a MacBook, memory is shared with the CPU. Ollama's default 4-bit 8B model uses about 5 GB with a short context,")
print("so it runs on a 16 GB Mac. Its 4-bit format also stores scales (about 4.8 bits per weight in Q4_K_M), so treat the")
print("int4 numbers above as a floor: Ollama's 4-bit 70B download is about 40 GB, not 33.")
