"""Chapter 4: dedup, grouped split, seal, scorecard. [SIM + LIVE tooling]"""
from collections import Counter

from decision import RULE
from lab import control_scores, setup
from scorecard import report
from splits import leaks
from tickets import load_tickets
import splits


def mask(pairs, split):
    """Print sealed-box ticket IDs as 'sealed': the book never names what is in the box."""
    return [tuple("sealed" if split.get(i) == "sealed" else i for i in p[:2]) + tuple(p[2:])
            for p in pairs]


def main():
    t = load_tickets()
    tickets, split, part, sealed_hash, *_ = setup()
    exact, close = splits.find_duplicates(t)
    print(f"exact duplicates: {mask(exact, split)}")
    print(f"near duplicates (Jaccard>=0.6): {mask(close, split) or 'none'}")
    naive = {x["id"]: ("train" if i % 5 < 3 else "dev" if i % 5 == 3 else "sealed")
             for i, x in enumerate(t)}
    print(f"naive split by line, leaks across splits: {mask(leaks(naive, t), split)}")
    print(f"grouped split leaks: {leaks(split, tickets) or 'none'}")
    for n in ("train", "dev", "regression", "sealed"):
        c = Counter(x["label"] for x in part[n])
        print(f"  {n:<10} n={len(part[n]):>2} " + " ".join(f"{k}={c[k]}" for k in sorted(c)))
    print(f"sealed hash: {sealed_hash}  (write it in the ledger; do not open)")
    print(f"ship rule: critical<={RULE['critical_max']}, gain>={RULE['min_gain']:+.2f} over control on sealed")
    s = control_scores(part)
    print(report("control dev", s["dev"]))
    print(report("control regression", s["regression"]))


if __name__ == "__main__":
    main()
