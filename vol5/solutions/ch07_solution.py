"""Chapter 7 exercise: Plant a fourth fault.

Change every training label `faq` to `refund` in a copy of the exported training data
and run the data check on it. The export is written to a temporary folder (the shipped
`runs/mlx-data-v0/` is not touched).

Predict first: does any automated check fire? Then relabel only two of the FAQ rows:
does a check fire now? If not, what would catch it?
"""
import _path  # noqa: F401

import json
import os
import tempfile
from collections import Counter

import debug
import mlxdata
import toytrain
from lab import setup
from scorecard import score

tickets, split, part, *_ = setup()
with tempfile.TemporaryDirectory() as d:
    mlxdata.export(tickets, split, d)
    before = Counter(r["messages"][-1]["content"] for r in debug.read_jsonl(os.path.join(d, "train.jsonl")))
    rows = debug.read_jsonl(os.path.join(d, "train.jsonl"))
    for r in rows:
        if r["messages"][-1]["content"] == "faq":
            r["messages"][-1]["content"] = "refund"
    with open(os.path.join(d, "train.jsonl"), "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(r) for r in rows) + "\n")
    after = Counter(r["messages"][-1]["content"] for r in rows)
    data_found = debug.check_data(d)
    trunc_found = debug.check_truncation(d, 256)
    # A quieter fault: only two FAQ rows relabelled, so every route is still present.
    mlxdata.export(tickets, split, d)
    rows = debug.read_jsonl(os.path.join(d, "train.jsonl"))
    faq_rows = [r for r in rows if r["messages"][-1]["content"] == "faq"]
    for r in faq_rows[:2]:
        r["messages"][-1]["content"] = "refund"
    with open(os.path.join(d, "train.jsonl"), "w", encoding="utf-8") as f:
        f.write("\n".join(json.dumps(r) for r in rows) + "\n")
    partial = Counter(r["messages"][-1]["content"] for r in rows)
    partial_found = debug.check_data(d)

fmt = lambda c: " ".join(f"{k}={c[k]}" for k in sorted(c))
print("train labels before:", fmt(before))
print("train labels after: ", fmt(after))
print("data check:", data_found or "no findings")
print("truncation check:", trunc_found or "no findings")
print("two faq rows relabelled:", fmt(partial))
print("data check:", partial_found or "no findings")
assert before["faq"] > 0 and after["faq"] == 0
assert data_found == ["DATA: route missing from train: faq (0 rows)"] and trunc_found == []
assert partial["faq"] > 0 and partial_found == []          # wrong but plausible: no check fires

# What catches it: the FAQ rows of the dev scorecard, after training on the damaged labels.
bad_train = [dict(t, label="refund" if t["label"] == "faq" else t["label"]) for t in part["train"]]
model, _ = toytrain.train(bad_train, part["dev"], epochs=30, lr=1.0)
s = score(part["dev"], {t["id"]: model.predict(t["text"]) for t in part["dev"]})
faq_right, faq_n = s["per_class"]["faq"]
print(f"toy trained with no faq rows, dev faq rows right: {faq_right}/{faq_n}")
assert faq_n > 0 and faq_right == 0
print("Coverage catches a vanished route; review catches the quiet one.")
print("ch07 solution: OK")
