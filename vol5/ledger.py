"""Experiment ledger and run records (Chapter 2).

HISTORY rows (docs/history-vol4-ledger.csv) are a verbatim copy of the Vol 4
ledger. They are read-only and never used as the comparator for a Vol 5 run."""
import csv
import json
import os
import platform
import sys
from datetime import datetime, timedelta, timezone

HERE = os.path.dirname(os.path.abspath(__file__))
HISTORY = os.path.join(HERE, "docs", "history-vol4-ledger.csv")
LEDGER = os.path.join(HERE, "docs", "ledger.csv")
IST = timezone(timedelta(hours=5, minutes=30))

COLUMNS = ["date_ist", "chapter", "change", "evidence", "base", "adapter_hash",
           "dataset_hash", "split_id", "template_id", "quantisation", "runtime",
           "runtime_version", "hardware", "decoding", "command", "n", "metric",
           "result", "interval", "decision", "decided_by", "notes"]

MATCH_KEYS = ("base", "template_id", "decoding", "runtime", "runtime_version",
              "hardware", "split_id", "dataset_hash", "quantisation")


def now_ist():
    return datetime.now(IST).strftime("%Y-%m-%d %H:%M IST")


def run_record(**kw):
    rec = {k: "" for k in COLUMNS}
    rec.update(kw)
    rec.setdefault("python", platform.python_version())
    return rec


def append(rec, path=LEDGER):
    new = not os.path.exists(path)
    with open(path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS, extrasaction="ignore")
        if new:
            w.writeheader()
        w.writerow(rec)


def history():
    with open(HISTORY, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def mismatches(a, b, keys=MATCH_KEYS, allow=()):
    """Keys on which two run records differ. A matched comparison has none,
    apart from the one thing you meant to change (allow).

    A required key missing from either record is a mismatch, even if both
    records omit it: absence is not an identity.
    """
    out = []
    for k in keys:
        if k in allow:
            continue
        av, bv = a.get(k, None), b.get(k, None)
        a_missing = av is None or av == ""
        b_missing = bv is None or bv == ""
        if a_missing or b_missing or str(av) != str(bv):
            out.append(k)
    return out


def save_json(rec, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(rec, f, indent=2, sort_keys=True)
        f.write("\n")


def load(path=LEDGER):
    """Read a ledger back as a list of row dicts (all values are strings)."""
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))
