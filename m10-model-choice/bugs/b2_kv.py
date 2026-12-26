"""BUG 2: KV cache size per token, in bytes, for an fp16 model."""


def kv_bytes_per_token(layers, kv_heads, head_dim, bytes_per_value=2):
    return layers * kv_heads * head_dim * bytes_per_value
