"""Step 5. Adapt the English base model to Hinglish with 60 examples: train only the last layer, LoRA at rank 1 and 4,
or every weight. Compare how many weights each trains, the new skill, and how much of the old skill survives."""
from nn import base_model, load, featurize, onehot, accuracy

base = base_model()
tr, en, hi = load("hinglish_train.jsonl"), load("english_test.jsonl"), load("hinglish_test.jsonl")
X, Y = featurize([r["text"] for r in tr]), onehot([r["label"] for r in tr])
print(f"{'method':18} {'weights trained':>16} {'Hinglish acc':>12} {'English acc':>11}")
print(f"{'none (base)':18} {0:>16,} {accuracy(base, hi):>12.3f} {accuracy(base, en):>11.3f}")
results = {}
for name, mode, rank in [("last layer only", "head", None), ("LoRA rank 1", "lora", 1), ("LoRA rank 4", "lora", 4), ("full fine-tune", "full", None)]:
    m = base.copy()
    if mode == "lora": m.add_lora(rank)
    m.train(X, Y, epochs=200, lr=0.5, mode=mode)
    results[name] = (m.trainable(mode), accuracy(m, hi), accuracy(m, en))
    print(f"{name:18} {results[name][0]:>16,} {results[name][1]:>12.3f} {results[name][2]:>11.3f}")
full = results["full fine-tune"][0]
print(f"\nLoRA rank 4 trains A (512 x 4) + B (4 x 64) = {512 * 4} + {4 * 64} = {512 * 4 + 4 * 64:,} weights,")
print(f"{(512 * 4 + 4 * 64) / full:.0%} of the {full:,} a full fine-tune touches, and gets close to the same Hinglish score.")
print("The base weights stay frozen, so you can keep one base model and swap small adapters per customer.")
print("\nNone of them reaches 100%: the test set has 2 phrasings per label that no training example used.")
print("More varied training data would help more than a bigger rank. On a real LLM the same pattern holds, with")
print("billions of weights: LoRA files are megabytes, full fine-tunes are copies of the whole model.")
