"""A tiny pure-Python classifier that learns the triage labels (Chapter 5). [SIM]

Softmax regression on bag-of-words: examples -> features -> predictions -> loss ->
gradient -> update -> validation, every number inspectable. It is a teaching
stand-in for the training loop, not a language model."""
import math
import random

from tickets import ROUTES, words


def vocab(tickets):
    return sorted({w for t in tickets for w in words(t["text"])})


def featurise(text, index):
    f = {}
    for w in words(text):
        if w in index:
            f[index[w]] = 1.0
    return f


class Toy:
    def __init__(self, vocab_list):
        self.vocab = vocab_list
        self.index = {w: i for i, w in enumerate(vocab_list)}
        self.W = [[0.0] * len(vocab_list) for _ in ROUTES]
        self.b = [0.0] * len(ROUTES)

    def logits(self, f):
        return [self.b[c] + sum(self.W[c][i] * v for i, v in f.items())
                for c in range(len(ROUTES))]

    def probs(self, text):
        z = self.logits(featurise(text, self.index))
        m = max(z)
        e = [math.exp(x - m) for x in z]
        s = sum(e)
        return [x / s for x in e]

    def predict(self, text):
        p = self.probs(text)
        return ROUTES[p.index(max(p))]

    def loss(self, tickets):
        """Mean cross-entropy: how surprised the model is by the right label."""
        tot = 0.0
        for t in tickets:
            p = self.probs(t["text"])[ROUTES.index(t["label"])]
            tot += -math.log(max(p, 1e-12))
        return tot / len(tickets)

    def step(self, tickets, lr):
        """One full-batch gradient step on the cross-entropy."""
        gW = [dict() for _ in ROUTES]
        gb = [0.0] * len(ROUTES)
        for t in tickets:
            f = featurise(t["text"], self.index)
            p = self.probs(t["text"])
            y = ROUTES.index(t["label"])
            for c in range(len(ROUTES)):
                d = p[c] - (1.0 if c == y else 0.0)
                gb[c] += d
                for i, v in f.items():
                    gW[c][i] = gW[c].get(i, 0.0) + d * v
        n = len(tickets)
        for c in range(len(ROUTES)):
            self.b[c] -= lr * gb[c] / n
            for i, g in gW[c].items():
                self.W[c][i] -= lr * g / n


def train(train_set, val_set, epochs=30, lr=1.0, every=1):
    model = Toy(vocab(train_set))
    curve = [(0, model.loss(train_set), model.loss(val_set))]
    for e in range(1, epochs + 1):
        model.step(train_set, lr)
        if e % every == 0:
            curve.append((e, model.loss(train_set), model.loss(val_set)))
    return model, curve


def shuffled_labels(tickets, seed=7):
    rng = random.Random(seed)
    labels = [t["label"] for t in tickets]
    rng.shuffle(labels)
    return [dict(t, label=y) for t, y in zip(tickets, labels)]


def write_csv(curve, path):
    with open(path, "w", encoding="utf-8") as f:
        f.write("epoch,train_loss,val_loss\n")
        for e, tr, va in curve:
            f.write(f"{e},{tr:.4f},{va:.4f}\n")


def ascii_curve(curve, width=40):
    top = max(max(tr, va) for _, tr, va in curve) or 1.0
    out = []
    for e, tr, va in curve:
        a, b = int(tr / top * width), int(va / top * width)
        row = [" "] * (width + 1)
        row[b] = "v"
        row[a] = "t" if a != b else "*"
        out.append(f"{e:>3} |{''.join(row)}| train={tr:.3f} val={va:.3f}")
    return "\n".join(out)
