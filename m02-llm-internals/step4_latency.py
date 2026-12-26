"""Step 4: where the time goes. Prefill (reading the prompt) vs decode (writing tokens one by one)."""
import time
from common.llm import stream_chat

FILLER = "The quarterly report shows steady growth in all regions. " * 40   # roughly 400 tokens


def measure(prompt, label):
    t0 = time.time(); first = None; n = 0; text = ""
    for piece in stream_chat([{"role": "user", "content": prompt}]):
        if first is None: first = time.time() - t0
        n += 1; text += piece
    total = time.time() - t0
    decode = total - (first or 0)
    rate = (n - 1) / decode if decode > 0 and n > 1 else float("nan")
    print(f"{label:34s} time to first token {first or 0:5.2f}s   total {total:5.2f}s   ~{rate:5.1f} pieces/s")
    return first, total


measure("Say OK.", "1. cold start (model may be loading)")
measure("Say OK.", "2. warm, tiny prompt")
measure(FILLER + "\nSummarise in one line.", "3. ~400-token prompt, short answer")
measure(FILLER * 4 + "\nSummarise in one line.", "4. ~1,600-token prompt, short answer")
measure("Write 150 words about invoices.", "5. tiny prompt, long answer")
print("\nRead it like this: a longer PROMPT raises time to first token (prefill).")
print("A longer ANSWER raises total time (decode), at roughly a fixed rate of tokens per second.")
