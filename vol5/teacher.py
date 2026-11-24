"""Review teacher outputs before they train a student (Chapter 8)."""
import hashlib
from collections import Counter


def sample(tickets, k, salt="review-v0"):
    """Deterministic review sample: k tickets ordered by salted hash."""
    key = lambda t: hashlib.sha256((salt + t["id"]).encode()).hexdigest()
    return sorted(tickets, key=key)[:k]


def review(teacher_labels, reviewed_labels):
    """Compare teacher labels with the author's labels on the review sample.
    Returns disagreements grouped by (author, teacher) pair, so a pattern shows."""
    diffs = [(i, reviewed_labels[i], teacher_labels[i]) for i in reviewed_labels
             if teacher_labels.get(i) != reviewed_labels[i]]
    return diffs, Counter((a, t) for _, a, t in diffs)


def filter_set(tickets, teacher_labels, drop_if):
    """Keep teacher-labelled tickets except the slice the review flagged.
    drop_if(ticket, teacher_label) -> True to send to the author instead."""
    keep, to_author = [], []
    for t in tickets:
        (to_author if drop_if(t, teacher_labels[t["id"]]) else keep).append(t)
    return keep, to_author
