"""Chapter 5: what training does. A pure-Python toy, then a broken run. [SIM]"""
import os

import debug
import toytrain
from lab import setup
from scorecard import report, score

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    tickets, split, part, *_ = setup()
    tr, dv = part["train"], part["dev"]
    model, curve = toytrain.train(tr, dv, epochs=30, lr=1.0, every=5)
    toytrain.write_csv(curve, os.path.join(HERE, "runs", "ch05-loss.csv"))
    print("healthy run (lr=1.0):")
    print(toytrain.ascii_curve(curve))
    print(report("toy on dev", score(dv, {t["id"]: model.predict(t["text"]) for t in dv})))
    print("broken run A: labels shuffled")
    _, ca = toytrain.train(toytrain.shuffled_labels(tr), dv, epochs=30, lr=1.0, every=5)
    print(toytrain.ascii_curve(ca))
    print("  diagnosis:", debug.check_training(ca) or ["none"])
    print("broken run B: learning rate 0.01")
    _, cb = toytrain.train(tr, dv, epochs=30, lr=0.01, every=5)
    print(toytrain.ascii_curve(cb))
    print("  diagnosis:", debug.check_training(cb) or ["none"])


if __name__ == "__main__":
    main()
