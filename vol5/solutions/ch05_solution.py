"""Chapter 5 exercise: Find the sweet spot.

Run the toy with learning rates 0.1, 1.0 and 10.0, for 30 steps each. `vol5/ch05.py`
is not edited: the rate is passed to the same `toytrain.train`.

Predict first: which one ends with the lowest validation loss, and does the lowest
training loss belong to the same run?
"""
import _path  # noqa: F401

import toytrain
from lab import setup

tickets, split, part, *_ = setup()
tr, dv = part["train"], part["dev"]
runs = {}
for lr in (0.1, 1.0, 10.0):
    _, curve = toytrain.train(tr, dv, epochs=30, lr=lr, every=5)
    runs[lr] = curve
    last = curve[-1]
    best_val = min(v for _, _, v in curve)
    print(f"lr={lr:<5} last step {last[0]}: train={last[1]:.3f} val={last[2]:.3f}   (lowest val seen {best_val:.3f})")

final_val = {lr: c[-1][2] for lr, c in runs.items()}
final_train = {lr: c[-1][1] for lr, c in runs.items()}
best_val_lr, best_train_lr = min(final_val, key=final_val.get), min(final_train, key=final_train.get)
print(f"lowest final validation loss: lr={best_val_lr}; lowest final training loss: lr={best_train_lr}")
assert best_val_lr == best_train_lr == 10.0      # on this toy and these 30 steps
assert final_train[0.1] > final_train[1.0] > final_train[10.0]
# The toy is a convex softmax regression: a large step does not blow it up here. A real
# run has no such guarantee, so the lesson is to read both curves, not to pick lr=10.
assert max(c[-1][2] - min(v for _, _, v in c) for c in runs.values()) < 0.05   # val barely rose after its best
print("ch05 solution: OK")
