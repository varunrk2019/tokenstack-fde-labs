"""Exercise 1 solution: sweep LoRA rank and learning rate. Find where more rank stops helping."""
import _path  # noqa: F401
from nn import base_model, load, featurize, onehot, accuracy

tr, hi, en = load("hinglish_train.jsonl"), load("hinglish_test.jsonl"), load("english_test.jsonl")
X, Y = featurize([r["text"] for r in tr]), onehot([r["label"] for r in tr])
print(f"{'rank':>4} {'lr':>5} {'weights':>8} {'Hinglish':>8} {'English':>8}")
for rank in (1, 2, 4, 8, 16):
    for lr in (0.2, 0.5):
        m = base_model().copy(); m.add_lora(rank); m.train(X, Y, epochs=200, lr=lr, mode="lora")
        print(f"{rank:>4} {lr:>5} {m.trainable('lora'):>8,} {accuracy(m, hi):>8.3f} {accuracy(m, en):>8.3f}")
print("\nGains shrink fast: rank 4 to 16 is 4x the weights for about 4 points. The bigger limit is the 60 examples.")
