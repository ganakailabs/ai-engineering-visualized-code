"""Chapter 1: one job, one gate, one control. [SIM]"""
import os

import taskcard
from lab import control_scores, setup
from scorecard import report

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    for name in ("task-card-vague.md", "task-card.md"):
        card = taskcard.parse(open(os.path.join(HERE, "data", "v0", name)).read())
        why = taskcard.check(card)
        print(f"{name}: " + ("gradable" if not why else "NOT gradable"))
        for w in why:
            print(f"  - {w}")
    tickets, split, part, *_ = setup()
    print("stub control on dev (a keyword rule, not a model):")
    print(report("  control", control_scores(part)["dev"]))


if __name__ == "__main__":
    main()
