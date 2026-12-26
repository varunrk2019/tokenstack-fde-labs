"""BUG 3. Capacity plan said 20 chats fit on the GPU. In production it ran out of memory at about 10."""


def kv_bytes_per_token(layers, kv_heads, head_dim, bytes_per_value=2):
    return layers * kv_heads * head_dim * bytes_per_value
