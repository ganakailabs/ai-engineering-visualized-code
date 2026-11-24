"""Shared setup for the chapter scripts: tickets, split, control."""
from scorecard import score
from splits import grouped_split, seal
from stubs import KeywordControl
from tickets import load_tickets

REGRESSION_IDS = {"T001", "T044", "T048"}   # Asha's #2001 thread + two money-word FAQs


def setup():
    tickets = load_tickets()
    split, exact, close = grouped_split(tickets, REGRESSION_IDS)
    part = {n: [t for t in tickets if split[t["id"]] == n]
            for n in ("train", "dev", "regression", "sealed")}
    sealed_hash = seal(tickets, {t["id"] for t in part["sealed"]})
    return tickets, split, part, sealed_hash, exact, close


def run_stub(model, tickets):
    return {t["id"]: model.predict(t["text"]) for t in tickets}


def control_scores(part):
    k = KeywordControl()
    return {n: score(part[n], run_stub(k, part[n])) for n in ("dev", "regression")}
