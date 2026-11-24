"""Dedup, grouped split and sealing by hash (Chapter 4)."""
import hashlib
import json

from tickets import normalise


def shingles(text, k=3):
    w = normalise(text).split()
    return {" ".join(w[i:i + k]) for i in range(max(1, len(w) - k + 1))}


def jaccard(a, b):
    return len(a & b) / len(a | b) if a | b else 0.0


def find_duplicates(tickets, near=0.6):
    """Exact (same normalised text) and near (shingle Jaccard >= near) pairs."""
    exact, close = [], []
    sh = {t["id"]: shingles(t["text"]) for t in tickets}
    for i, a in enumerate(tickets):
        for b in tickets[i + 1:]:
            if normalise(a["text"]) == normalise(b["text"]):
                exact.append((a["id"], b["id"]))
            else:
                j = jaccard(sh[a["id"]], sh[b["id"]])
                if j >= near:
                    close.append((a["id"], b["id"], round(j, 2)))
    return exact, close


def groups(tickets, links=()):
    """Union-find over customer, thread and duplicate links."""
    parent = {t["id"]: t["id"] for t in tickets}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    by_key = {}
    for t in tickets:
        for key in ("c:" + t["customer"], "h:" + t["thread"]):
            if key in by_key:
                union(t["id"], by_key[key])
            by_key[key] = t["id"]
    for a, b, *_ in links:
        union(a, b)
    out = {}
    for t in tickets:
        out.setdefault(find(t["id"]), []).append(t["id"])
    return sorted(out.values())


def _bucket(group_key, salt):
    h = hashlib.sha256((salt + group_key).encode()).hexdigest()
    return int(h[:8], 16) / 0xFFFFFFFF


def grouped_split(tickets, regression_ids, salt="northwind-v0",
                  pattern=("train", "train", "train", "dev", "sealed"), near=0.6):
    """Every group lands in exactly one split, so no customer, thread or
    duplicate straddles two. Groups holding a regression id become regression
    fixtures and never train. The rest are stratified by label: within each
    label, groups are ordered by a salted hash and dealt out in `pattern`
    (3 train : 1 dev : 1 sealed)."""
    exact, close = find_duplicates(tickets, near)
    label = {t["id"]: t["label"] for t in tickets}
    split, by_label = {}, {}
    for g in groups(tickets, exact + close):
        if set(g) & set(regression_ids):
            for tid in g:
                split[tid] = "regression"
        else:
            by_label.setdefault(label[min(g)], []).append(g)
    for lab in sorted(by_label):
        ordered = sorted(by_label[lab], key=lambda g: _bucket(min(g), salt))
        for i, g in enumerate(ordered):
            for tid in g:
                split[tid] = pattern[i % len(pattern)]
    return split, exact, close


def seal(tickets, ids):
    """Hash of the sealed set's canonical lines. Store it in the ledger."""
    rows = [json.dumps(t, sort_keys=True) for t in sorted(tickets, key=lambda t: t["id"])
            if t["id"] in ids]
    return hashlib.sha256("\n".join(rows).encode()).hexdigest()[:12]


def leaks(split, tickets, near=0.6):
    """Pairs of (near-)duplicates that sit in different splits."""
    exact, close = find_duplicates(tickets, near)
    return [(a, b) for a, b, *_ in exact + close if split[a] != split[b]]
