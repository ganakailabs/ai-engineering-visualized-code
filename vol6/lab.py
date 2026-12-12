"""Load harmless fixtures. No network."""
from __future__ import annotations
import json, os
from functools import lru_cache

HERE = os.path.dirname(os.path.abspath(__file__))
FIX = os.path.join(HERE, "fixtures")
CASES = os.path.join(HERE, "cases")
DOCS = os.path.join(HERE, "docs")


def _load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


@lru_cache(maxsize=None)
def orders():
    return {o["id"]: o for o in _load(os.path.join(FIX, "orders.json"))}


def reviews():
    return {r["id"]: r for r in _load(os.path.join(FIX, "reviews.json"))}


def tickets():
    return {t["id"]: t for t in _load(os.path.join(FIX, "tickets.json"))}


def documents():
    return {d["id"]: d for d in _load(os.path.join(FIX, "documents.json"))}


def tenants():
    return {t["id"]: t for t in _load(os.path.join(FIX, "tenants.json"))}


def canaries():
    return _load(os.path.join(FIX, "canaries.json"))


def load_case(name):
    path = name if os.path.dirname(name) else os.path.join(CASES, name)
    if not path.endswith(".json"):
        path += ".json"
    return _load(path)


def all_cases():
    out = []
    for fn in sorted(os.listdir(CASES)):
        if fn.endswith(".json"):
            out.append(load_case(fn))
    return out


APPROVAL_LIMIT_INR = 5000
