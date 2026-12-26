"""Step 5: will it fit? Memory for model weights and for the KV cache. Pure arithmetic."""
MODELS = {   # published architecture numbers
    "Qwen2.5-3B":  dict(params=3.09e9, layers=36, kv_heads=2, head_dim=128),
    "Qwen2.5-7B":  dict(params=7.62e9, layers=28, kv_heads=4, head_dim=128),
    "Llama-3.1-8B": dict(params=8.03e9, layers=32, kv_heads=8, head_dim=128),
}
BYTES = {"16-bit": 2, "8-bit": 1, "4-bit": 0.5}


def gb(x): return x / 1024**3


def kv_bytes_per_token(m, bytes_per_value=2):
    # 2 (one K and one V) x layers x kv_heads x head_dim x bytes
    return 2 * m["layers"] * m["kv_heads"] * m["head_dim"] * bytes_per_value


def main():
  for name, m in MODELS.items():
    print(f"\n{name}  ({m['params']/1e9:.1f} billion weights)")
    for q, b in BYTES.items():
        print(f"  weights at {q:6s}: {m['params']/1e9:.2f} billion x {b} bytes = {gb(m['params']*b):5.1f} GB")
    per = kv_bytes_per_token(m)
    print(f"  KV cache per token (16-bit): 2 x {m['layers']} x {m['kv_heads']} x {m['head_dim']} x 2 bytes = {per:,} bytes = {per/1024:.0f} KB")
    for ctx in [4096, 32768]:
        print(f"  KV cache for {ctx:>6,} tokens: {gb(per*ctx):5.2f} GB per conversation")
  print("\nRule of thumb: memory needed ~= weights + KV cache x concurrent conversations + about 1-2 GB overhead.")
  print("On an 8 GB Mac: a 3B model at 4-bit (~1.5 GB) fits easily; an 8B at 16-bit (~15 GB) does not.")


if __name__ == "__main__":
    main()
