"""A tiny text classifier in numpy, small enough to read in one sitting, used to show fine-tuning, LoRA and distillation
without a GPU. Real LLMs are the same idea with billions of weights instead of thousands."""
import json, os, re, zlib
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LABELS = ["late", "damaged", "refund", "payment", "account"]
DIM, HID = 512, 64


def load(name):
    return [json.loads(l) for l in open(os.path.join(HERE, "data", name))]


def featurize(texts):
    """Hashing trick: each word and word pair lands in one of 512 buckets. No vocabulary to maintain."""
    X = np.zeros((len(texts), DIM), dtype=np.float32)
    for i, t in enumerate(texts):
        w = re.findall(r"[a-z]+", t.lower())
        for tok in w + [a + "_" + b for a, b in zip(w, w[1:])]:
            X[i, zlib.crc32(tok.encode()) % DIM] = 1.0
    return X


def onehot(labels):
    Y = np.zeros((len(labels), len(LABELS)), dtype=np.float32)
    for i, l in enumerate(labels): Y[i, LABELS.index(l)] = 1
    return Y


class MLP:
    """x -> W1 (512x64) -> ReLU -> W2 (64x5) -> softmax. Optional LoRA on W1: W1 + A @ B, with A 512xr and B rx64."""
    def __init__(self, seed=0):
        r = np.random.default_rng(seed)
        self.W1 = r.normal(0, 0.05, (DIM, HID)).astype(np.float32); self.b1 = np.zeros(HID, np.float32)
        self.W2 = r.normal(0, 0.05, (HID, len(LABELS))).astype(np.float32); self.b2 = np.zeros(len(LABELS), np.float32)
        self.A = self.B = None

    def add_lora(self, rank, seed=1):
        r = np.random.default_rng(seed)
        self.A = r.normal(0, 0.05, (DIM, rank)).astype(np.float32)
        self.B = np.zeros((rank, HID), np.float32)        # B starts at zero, so the adapted model starts identical to the base

    def w1(self):
        return self.W1 if self.A is None else self.W1 + self.A @ self.B

    def forward(self, X):
        h = np.maximum(0, X @ self.w1() + self.b1)
        z = h @ self.W2 + self.b2
        z -= z.max(1, keepdims=True); p = np.exp(z); p /= p.sum(1, keepdims=True)
        return h, p

    def predict(self, texts):
        return [LABELS[i] for i in self.forward(featurize(texts))[1].argmax(1)]

    def train(self, X, Y, epochs=60, lr=0.5, mode="full", soft=None):
        """mode 'full' updates every weight, 'lora' updates only A and B (base frozen), 'head' only W2."""
        target = Y if soft is None else soft
        for _ in range(epochs):
            h, p = self.forward(X)
            dz = (p - target) / len(X)
            dW2 = h.T @ dz; db2 = dz.sum(0)
            dh = dz @ self.W2.T; dh[h <= 0] = 0
            dW1 = X.T @ dh; db1 = dh.sum(0)
            if mode == "full":
                self.W1 -= lr * dW1; self.b1 -= lr * db1; self.W2 -= lr * dW2; self.b2 -= lr * db2
            elif mode == "lora":
                dA = dW1 @ self.B.T; dB = self.A.T @ dW1
                self.A -= lr * dA; self.B -= lr * dB
            elif mode == "head":
                self.W2 -= lr * dW2; self.b2 -= lr * db2

    def trainable(self, mode):
        if mode == "full": return self.W1.size + self.b1.size + self.W2.size + self.b2.size
        if mode == "lora": return self.A.size + self.B.size
        if mode == "head": return self.W2.size + self.b2.size

    def copy(self):
        m = MLP(); m.__dict__ = {k: (v.copy() if isinstance(v, np.ndarray) else v) for k, v in self.__dict__.items()}
        return m


def accuracy(model, rows):
    pred = model.predict([r["text"] for r in rows])
    return sum(p == r["label"] for p, r in zip(pred, rows)) / len(rows)


def base_model():
    """'Pretrain' on 600 English tickets (a few seconds the first time, then loaded from data/base_model.npz)."""
    path = os.path.join(HERE, "data", "base_model.npz")
    m = MLP()
    if os.path.exists(path):
        z = np.load(path); m.W1, m.b1, m.W2, m.b2 = z["W1"], z["b1"], z["W2"], z["b2"]
        return m
    rows = load("english.jsonl")
    m.train(featurize([r["text"] for r in rows]), onehot([r["label"] for r in rows]), epochs=300, lr=0.5)
    np.savez(path, W1=m.W1, b1=m.b1, W2=m.W2, b2=m.b2)
    return m
