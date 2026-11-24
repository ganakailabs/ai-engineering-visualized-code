"""Dataset checks, hash, author review log and data card (Chapter 3)."""
import csv
import hashlib
import json
import os
from collections import Counter

from tickets import DATA, ROUTES

REQUIRED = ("id", "customer", "thread", "text", "label", "tags")


def validate(tickets):
    """Return a list of problems; empty means the schema holds."""
    problems, seen = [], set()
    for i, t in enumerate(tickets):
        missing = [k for k in REQUIRED if k not in t]
        if missing:
            problems.append(f"line {i + 1}: missing {missing}")
            continue
        if t["id"] in seen:
            problems.append(f"{t['id']}: duplicate id")
        seen.add(t["id"])
        if t["label"] not in ROUTES:
            problems.append(f"{t['id']}: label {t['label']!r} not in {ROUTES}")
        if not t["text"].strip():
            problems.append(f"{t['id']}: empty text")
    return problems


def dataset_hash(tickets):
    """sha256 over canonical JSON lines, sorted by id. First 12 hex chars."""
    lines = [json.dumps(t, sort_keys=True, ensure_ascii=False)
             for t in sorted(tickets, key=lambda t: t["id"])]
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()[:12]


def ticket_hash(ticket):
    """Short hash of the ticket id and text. A later edit of the wording
    is not covered by an earlier review row."""
    payload = json.dumps({"id": ticket["id"], "text": ticket["text"]},
                         sort_keys=True, ensure_ascii=False)
    return hashlib.sha256(payload.encode()).hexdigest()[:12]


def load_review_log(path=None):
    path = path or os.path.join(DATA, "v0", "review-log.csv")
    if not os.path.exists(path):
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def review_status(tickets, log):
    """Completion requires pass 1 and pass 2, bound to the current ticket text.

    Second-pass label changes are the only ones counted as `changed`.
    """
    known = {t["id"]: t for t in tickets}
    by_id = {}
    unknown = []
    for r in log:
        tid = r.get("id")
        if tid not in known:
            unknown.append(tid)
            continue
        by_id.setdefault(tid, {})[str(r.get("pass", ""))] = r
    reviewed_ids, pending, stale, changed = [], [], [], []
    for t in tickets:
        rows = by_id.get(t["id"], {})
        p1, p2 = rows.get("1"), rows.get("2")
        if not (p1 and p2):
            pending.append(t["id"])
            continue
        recorded = [p1.get("ticket_hash"), p2.get("ticket_hash")]
        expected = ticket_hash(t)
        if any(h and h != expected for h in recorded):
            stale.append(t["id"])
            pending.append(t["id"])
            continue
        reviewed_ids.append(t["id"])
        if p2.get("old_label") and p2["old_label"] != p2.get("new_label"):
            changed.append(p2)
    return {"reviewed": len(reviewed_ids), "pending": pending, "changed": changed,
            "unknown": unknown, "stale": stale}


def apply_review(tickets, log):
    """Apply second-pass label changes only. Never invents an agreement figure."""
    new = {r["id"]: r["new_label"] for r in log
           if str(r.get("pass")) == "2" and r.get("new_label")}
    return [dict(t, label=new.get(t["id"], t["label"])) for t in tickets]


def data_card(tickets, log, version="v0", author="Prateek Singh"):
    counts = Counter(t["label"] for t in tickets)
    tags = Counter(tag for t in tickets for tag in t["tags"])
    st = review_status(tickets, log)
    status = ("author-reviewed" if not st["pending"]
              else f"DRAFT: {len(st['pending'])} of {len(tickets)} not yet reviewed")
    lines = [f"# Data card: Northwind triage {version}", "",
             "- **What it is:** fictional, authored Northwind Goods support tickets, one route label each.",
             "- **Not:** a sample of real customers. No personal data.",
             f"- **Labels:** {', '.join(ROUTES)}. Label guide: `LABEL_GUIDE.md`.",
             f"- **Reviewer:** {author} (author review). No second reviewer; no agreement figure is reported.",
             f"- **Review status:** {status}.",
             f"- **Second-pass changes:** {len(st['changed'])} (listed in `review-log.csv`).",
             f"- **Count:** {len(tickets)} tickets; " + ", ".join(f"{k}={counts[k]}" for k in ROUTES) + ".",
             "- **Slices:** " + ", ".join(f"{k}={v}" for k, v in sorted(tags.items())) + ".",
             f"- **Hash:** `{dataset_hash(tickets)}` (sha256 of canonical JSON lines, first 12 hex).",
             "- **Rights:** written for this book by the author; companion-repo licence applies.",
             ]
    return "\n".join(lines) + "\n"
