"""Fine-tune debug checks: DATA, FORMAT, TRAINING (Chapter 7).

Each check reads evidence (files and run records), not vibes."""
import json
import os
from collections import Counter

from splits import find_duplicates
from tickets import ROUTES


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        return [json.loads(x) for x in f if x.strip()]


def user_text(row):
    return next(m["content"] for m in row["messages"] if m["role"] == "user")


def check_data(folder, near=0.6, routes=ROUTES):
    """Leaks between train and test files, route coverage and label balance in train.

    Coverage is checked against the expected route list, so a route with zero
    training rows is reported. The imbalance test then compares the routes that
    are present. Neither check can see a label that is wrong but keeps the
    counts plausible; only review catches that."""
    found = []
    rows = {n: read_jsonl(os.path.join(folder, n + ".jsonl"))
            for n in ("train", "valid", "test") if os.path.exists(os.path.join(folder, n + ".jsonl"))}
    tickets = [{"id": f"{n}:{i}", "text": user_text(r)}
               for n, rs in rows.items() for i, r in enumerate(rs)]
    exact, close = find_duplicates(tickets, near)
    cross = [(a, b) for a, b, *_ in exact + close if a.split(":")[0] != b.split(":")[0]]
    if cross:
        found.append(f"DATA: {len(cross)} train/eval duplicate pairs, e.g. {cross[0]}")
    labels = Counter(r["messages"][-1]["content"] for r in rows.get("train", []))
    missing = [r for r in routes if labels.get(r, 0) == 0]
    if labels and missing:
        found.append(f"DATA: route missing from train: {', '.join(missing)} (0 rows)")
    if labels and max(labels.values()) > 3 * max(1, min(labels.values())):
        found.append(f"DATA: label imbalance in train {dict(labels)}")
    return found


FORMAT_KEYS = ("template_id", "chat_template")   # template_id already hashes the system prompt


def check_format(train_rec, serve_rec, keys=FORMAT_KEYS):
    """The prompt contract at serving must match the one at training.

    A required field that is missing or empty in either record is a finding of its
    own, reported before any comparison: two missing values must never pass as a
    match (None == None). mlxdata.template_id() hashes the format and the system
    prompt, so a changed system prompt shows up as a template_id difference."""
    found = [f"FORMAT: {k} missing or empty in {side} record"
             for k in keys
             for side, rec in (("train", train_rec), ("serve", serve_rec))
             if not str(rec.get(k) or "").strip()]
    if found:
        return found
    for k in keys:
        if train_rec[k] != serve_rec[k]:
            found.append(f"FORMAT: {k} differs (train={train_rec[k]!r} serve={serve_rec[k]!r})")
    return found


def approx_tokens(text):
    """Rough count: words x 1.3, flagged as approximate. Use the real tokenizer
    on the Mac (mlx-lm prints truncation warnings) for the true figure."""
    return int(len(text.split()) * 1.3) + 1


def check_truncation(folder, max_seq_length, overhead=40):
    found = []
    for n in ("train", "valid"):
        p = os.path.join(folder, n + ".jsonl")
        if not os.path.exists(p):
            continue
        for i, r in enumerate(read_jsonl(p)):
            est = approx_tokens(user_text(r)) + overhead
            if est > max_seq_length:
                found.append(f"FORMAT: {n} row {i} ~{est} tokens (approx) > max_seq_length {max_seq_length}; "
                             "the label at the end may be cut off")
    return found


def check_training(curve):
    """curve: [(step, train_loss, val_loss)]. Flags memorising and divergence."""
    found = []
    if len(curve) < 3:
        return found
    best = min(range(len(curve)), key=lambda i: curve[i][2])
    if curve[-1][1] < curve[0][1] * 0.5 and curve[-1][2] > curve[best][2] * 1.1:
        found.append(f"TRAINING: train loss fell but val rose after step {curve[best][0]} (memorising)")
    if curve[-1][1] > curve[0][1] * 0.9:
        found.append("TRAINING: train loss barely moved (learning rate too low or too few steps)")
    if any(v != v or v > curve[0][1] * 3 for _, v, _ in curve):
        found.append("TRAINING: train loss exploded (learning rate too high?)")
    return found
