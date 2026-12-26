"""Step 6. Distillation: a big, expensive 'teacher' labels lots of unlabelled tickets once; a small 'student' learns
from those labels and then runs cheaply. Here the teacher is simulated (see note), the student is the LoRA model."""
import numpy as np
from nn import base_model, load, featurize, onehot, accuracy, MLP

gold, pool, hi = load("hinglish_train.jsonl"), load("hinglish_unlabelled.jsonl"), load("hinglish_test.jsonl")
# The teacher stands in for a large model that already understands Hinglish well. We simulate it by training on the pool's
# true labels (which a real team would not have). In real life you'd call the large model's API on each pool ticket.
teacher = base_model().copy()
teacher.train(featurize([r["text"] for r in pool]), onehot([r["label"] for r in pool]), epochs=200, mode="full")
t_labels = teacher.predict([r["text"] for r in pool])
rng = np.random.default_rng(5)                 # a real teacher makes mistakes: flip 10% of its labels to a wrong class
for i in rng.choice(len(pool), size=len(pool) // 10, replace=False):
    t_labels[i] = next(l for l in rng.permutation(["late", "damaged", "refund", "payment", "account"]) if l != t_labels[i])
agree = sum(a == r["label"] for a, r in zip(t_labels, pool)) / len(pool)
print(f"teacher's labels on the {len(pool)} unlabelled tickets: {agree:.0%} right (10% wrong on purpose)")

s1 = base_model().copy(); s1.add_lora(4)
s1.train(featurize([r["text"] for r in gold]), onehot([r["label"] for r in gold]), epochs=200, mode="lora")
s2 = base_model().copy(); s2.add_lora(4)
texts = [r["text"] for r in gold] + [r["text"] for r in pool]
labels = [r["label"] for r in gold] + t_labels
s2.train(featurize(texts), onehot(labels), epochs=200, mode="lora")
print(f"student, 60 human labels only           : Hinglish acc {accuracy(s1, hi):.3f}")
print(f"student, 60 human + {len(pool)} teacher labels : Hinglish acc {accuracy(s2, hi):.3f}\n")

PER_CALL_TEACHER, PER_CALL_STUDENT = 0.004, 0.0003      # EXAMPLE $ per ticket
print("Cost, worked (example prices):")
print(f"   label the pool once with the teacher: {len(pool)} x ${PER_CALL_TEACHER} = ${len(pool) * PER_CALL_TEACHER:.2f}")
day = 20_000
print(f"   then {day:,} tickets/day: teacher ${day * PER_CALL_TEACHER:,.0f}/day vs student ${day * PER_CALL_STUDENT:,.0f}/day")
print("The student ends up about as good as the teacher's labels, sometimes better, because training smooths over")
print("scattered mistakes. Spot-check a sample of teacher labels by hand before you train on them.")
print("Check the provider's terms first: some forbid using their outputs to train another model.")
