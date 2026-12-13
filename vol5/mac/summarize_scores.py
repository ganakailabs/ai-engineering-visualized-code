"""Print a scorecard from score_mlx.py JSONL, mapped back to tickets by split order.

Scores use the v0 labels (author-reviewed 13 December 2026, no change). Not a sealed-set opener.
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from lab import setup  # noqa: E402
from scorecard import report, score  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pred", required=True)
    ap.add_argument("--split", required=True, choices=("dev", "regression", "train"))
    ap.add_argument("--name", required=True)
    a = ap.parse_args()
    tickets, split, part, *_ = setup()
    rows = [json.loads(x) for x in open(a.pred) if x.strip()]
    group = part[a.split]
    if len(rows) != len(group):
        raise SystemExit(f"row count {len(rows)} != {a.split} size {len(group)}")
    preds = {}
    mismatches = []
    for r, t in zip(rows, group):
        if r["gold"] != t["label"]:
            mismatches.append((t["id"], r["gold"], t["label"]))
        preds[t["id"]] = r["pred"]
    if mismatches:
        raise SystemExit(f"gold/label mismatch, mapping is wrong: {mismatches}")
    s = score(group, preds)
    print(report(a.name, s))
    print("ids:", " ".join(f"{t['id']}={preds[t['id']]}" for t in group))
    print("NOTE: training and scores use the v0 ticket labels (author-reviewed 13 December 2026, no change).")


if __name__ == "__main__":
    main()
