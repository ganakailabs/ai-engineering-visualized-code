"""Release evidence for the Llama 3.2 1B adapter (Chapter 14).

Reads data/v0/release-evidence.json and works out which lines of the decision record are
still blank. Nothing is filled in here: a null value stays blank, and a blank line means
not yet. When the author's values arrive they go into the JSON file, and the verdict is
recomputed by decision.two_line, i.e. by the Chapter 4 rule."""
import json
import os

import licence

HERE = os.path.dirname(os.path.abspath(__file__))
EVIDENCE = os.path.join(HERE, "data", "v0", "release-evidence.json")
BLANK = ("AWAITING-AUTHOR",)


def load(path=EVIDENCE):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def sealed_scores(ev):
    s = ev["sealed"]
    mk = lambda d: {"n": s["n"], "acc": d["right"] / s["n"], "critical": ["x"] * d["critical"]}
    return mk(s["control"]), mk(s["candidate"])


def cost_inputs(ev):
    return {k: v["value"] for k, v in ev["cost_inputs"].items()}


def missing_lines(ev):
    """Names of the release-record lines that are still blank."""
    out = []
    if ev.get("vol3_fixtures") is None:
        out.append("Vol 3 fixtures")
    total, missing = licence.worksheet(cost_inputs(ev))
    if total is None:
        out.extend(k.replace("_", " ") for k in missing)
    return out


def blank_cost_inputs(ev):
    return [k for k, v in ev["cost_inputs"].items() if v["value"] is None]


def worksheet(ev):
    return licence.worksheet(cost_inputs(ev))
