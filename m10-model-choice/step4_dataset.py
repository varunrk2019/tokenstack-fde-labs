"""Step 4. Fine-tuning data is most of the work. Turn labelled tickets into chat-format JSONL, remove duplicates,
split by customer so the test set holds people the model never saw, and check for test examples leaking into training."""
import json, os, random, re
from nn import load, HERE

SYSTEM = "Classify the support ticket as one of: late, damaged, refund, payment, account. Reply with the label only."
rows = load("hinglish_train.jsonl")


def norm(t):
    return re.sub(r"ord-\d+", "ord-#", t.lower()).strip()


seen, uniq = set(), []
for r in rows:
    k = norm(r["text"])
    if k not in seen:
        seen.add(k); uniq.append(r)
print(f"{len(rows)} labelled rows, {len(rows) - len(uniq)} near-duplicates removed (same text apart from the order number), {len(uniq)} left")

custs = sorted({r["customer"] for r in uniq})
random.Random(3).shuffle(custs)
valid_c = set(custs[: max(1, len(custs) // 5)])
train = [r for r in uniq if r["customer"] not in valid_c]
valid = [r for r in uniq if r["customer"] in valid_c]
print(f"split by customer: {len(custs)} customers -> {len(custs) - len(valid_c)} for training ({len(train)} rows), {len(valid_c)} for validation ({len(valid)} rows)")
print("   Splitting by row instead would put the same customer's near-identical tickets on both sides and inflate the score.\n")

test = load("hinglish_test.jsonl")
train_keys = {norm(r["text"]) for r in train}
leaks = [r for r in test if norm(r["text"]) in train_keys]
print(f"contamination check: {len(leaks)} of {len(test)} test tickets appear word for word in training ({len(leaks) / len(test):.0%}).")
print("   With only 6 phrasings per label, overlap is expected here; report scores on the non-overlapping part too.\n")

out = os.path.join(HERE, "data", "ft"); os.makedirs(out, exist_ok=True)
for name, part in [("train.jsonl", train), ("valid.jsonl", valid)]:
    with open(os.path.join(out, name), "w") as f:
        for r in part:
            f.write(json.dumps({"messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": r["text"]},
                                             {"role": "assistant", "content": r["label"]}]}, ensure_ascii=False) + "\n")
print("wrote data/ft/train.jsonl and valid.jsonl in the chat format that mlx-lm, Unsloth and most hosted fine-tuning APIs accept. First line:")
print("  ", open(os.path.join(out, "train.jsonl")).readline().strip())
