# Lab 10 bugs, explained

**b1_split.** A random row split put 9 customers on both sides. Their tickets are near copies of each other, so validation measures memory, not generalisation. Split by the thing that repeats (customer, account, document, conversation), then by rows within it if you must.

**b2_kv.** The cache stores a key vector and a value vector for every token, layer and KV head, so there's a factor of 2. Llama 3 8B: 2 x 32 x 8 x 128 x 2 bytes = 131,072 bytes per token. Forgetting it halves your memory estimate, and the server runs out of memory under load.

**b3_lora_init.** LoRA adds A @ B to a frozen weight. If B starts at zero, A @ B is zero and the adapted model starts exactly as the base model, then moves only as far as training pushes it. With both random, training starts from a damaged model.

**b4_quant.** Using the mean absolute weight as the range means every weight larger than the mean gets clipped to 127 x scale. The big weight (0.4) came back as about 0.04. Use the largest absolute value in the row (or group) so nothing is clipped, and the only error is rounding: at most half a step.
