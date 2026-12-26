"""Step 1: tokens. Same meaning, very different token counts, so very different cost and speed."""
from common import llm

SAMPLES = {
    "English": "Please send me the invoice for December by Friday.",
    "Hindi": "कृपया मुझे शुक्रवार तक दिसंबर का चालान भेजें।",
    "JSON": '{"invoice_id": "INV-2026-12-0042", "amount": 125000.50, "currency": "INR", "due": "2026-12-26"}',
    "Numbers": "4111 1111 1111 1111 3.14159265358979 1234567890",
    "Python": "def total(xs):\n    return sum(x['amount'] for x in xs if x.get('paid'))",
}


def prompt_tokens(text):
    before = llm.USAGE["prompt_tokens"]
    llm.chat([{"role": "user", "content": text}], temperature=0)
    return llm.USAGE["prompt_tokens"] - before


overhead = prompt_tokens(".") - 1          # tokens the chat template adds around every message
print(f"Chat template overhead: about {overhead} tokens per call\n")
print(f"{'text':10s} {'chars':>6s} {'tokens':>7s} {'chars/token':>12s}")
rows = {}
for name, txt in SAMPLES.items():
    n = prompt_tokens(txt) - overhead
    rows[name] = n
    print(f"{name:10s} {len(txt):>6d} {n:>7d} {len(txt)/max(n,1):>12.2f}")
ratio = rows["Hindi"] / max(rows["English"], 1)
print(f"\nThe Hindi sentence uses {ratio:.1f}x the tokens of the English one for the same meaning.")
print("Same message, higher cost and slower answers. Check this before you quote a price to a customer.")
