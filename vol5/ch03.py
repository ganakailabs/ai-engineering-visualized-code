"""Chapter 3: datasets you can trust. LIVE tooling, no model."""
import os

import dataset
from tickets import load_tickets

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    t = load_tickets()
    print("schema problems:", dataset.validate(t) or "none")
    print("dataset hash:", dataset.dataset_hash(t))
    log = dataset.load_review_log()
    st = dataset.review_status(t, log)
    print(f"author review: {st['reviewed']} reviewed, {len(st['pending'])} pending")
    ex = dataset.load_review_log(os.path.join(HERE, "data", "examples", "review-log.example.csv"))
    print("example log (format only, not a real review):")
    for r in dataset.review_status(t, ex)["changed"]:
        print(f"  {r['id']} pass {r['pass']}: {r['old_label']} -> {r['new_label']}")
    print(dataset.data_card(t, log), end="")


if __name__ == "__main__":
    main()
