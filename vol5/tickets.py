"""Northwind triage fixtures for Vol 5 (fictional, authored).

The tickets in data/v0/tickets.jsonl are fictional Northwind Goods cases written
for the book. They are not a real customer population. The author (Prateek Singh)
reviewed all 48 labels twice, on 12 and 13 December 2026, and changed none; the
record is data/v0/review-log.csv. One reviewer, so no agreement figure exists.
"""
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
ROUTES = ("delivery", "refund", "warranty", "faq")
MONEY = {"refund", "warranty"}          # money questions: never send these to FAQ


def load_tickets(path=None):
    path = path or os.path.join(DATA, "v0", "tickets.jsonl")
    with open(path, encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]


def normalise(text):
    """Lowercase, drop order numbers and punctuation, squeeze spaces."""
    text = re.sub(r"#\d+", " ", text.lower())
    text = re.sub(r"[^a-z0-9' ]+", " ", text)
    return " ".join(text.split())


def words(text):
    return normalise(text).split()
