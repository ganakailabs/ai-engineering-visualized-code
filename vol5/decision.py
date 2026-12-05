"""Ship / not yet / don't ship from evidence (Chapters 4, 11, 14).

The ship rule is written before training (Chapter 4) and applied here.
A blank or omitted evidence flag means not yet, never ship.
Interval overlap is descriptive only; the comparison is a paired table
plus the pre-registered gain and critical-error rule, not a Wilson test.
"""

RULE = {"critical_max": 0, "min_gain": 0.05, "n_min": 0}


def decide(control, candidate, sealed_clean, rule=RULE, evidence_ok=False, paired=None):
    """control/candidate: scorecard dicts on the sealed set. Returns (verdict, reasons).

    evidence_ok defaults to False: incomplete review, missing run record, or an
    unopened sealed set cannot become a ship verdict by omission.
    """
    blockers = []
    notes = []
    if not evidence_ok:
        return "not yet", ["evidence incomplete: run record or review missing"]
    if not sealed_clean:
        return "not yet", ["sealed set reopened: result is contaminated"]
    if candidate["n"] < rule["n_min"]:
        blockers.append(f"n={candidate['n']} below planned {rule['n_min']}")
    if len(candidate["critical"]) > rule["critical_max"]:
        return "don't ship", [f"critical={len(candidate['critical'])} > {rule['critical_max']}"]
    gain = candidate["acc"] - control["acc"]
    if gain < rule["min_gain"]:
        return "don't ship", [f"gain {gain:+.3f} < required {rule['min_gain']:+.3f}"]
    if paired:
        notes.append(
            "paired (descriptive, not a superiority test): "
            f"both_right={paired.get('both_right', '?')} "
            f"both_wrong={paired.get('both_wrong', '?')} "
            f"only_candidate={paired.get('only_candidate', '?')} "
            f"only_control={paired.get('only_control', '?')}"
        )
    reasons = blockers + notes
    if blockers:
        return "not yet", reasons
    return "ship", reasons or [f"gain {gain:+.3f}, no critical errors"]


def quality_gate(control, candidate, rule=RULE):
    """The Ch 4 rule on the scores alone: "don't ship" or "passes".

    candidate=None means the comparison has not been run: "not measured"."""
    if candidate is None:
        return "not measured", ["sealed test not opened"]
    if len(candidate["critical"]) > rule["critical_max"]:
        return "don't ship", [f"critical={len(candidate['critical'])} > {rule['critical_max']}"]
    gain = candidate["acc"] - control["acc"]
    if gain < rule["min_gain"]:
        return "don't ship", [f"gain {gain:+.3f} < required {rule['min_gain']:+.3f}"]
    return "passes", [f"gain {gain:+.3f}, no critical errors"]


def two_line(control, candidate, missing, sealed_clean=True, rule=RULE):
    """Quality gate and release evidence as two separate lines, plus the overall verdict.

    One order (Chapter 14): (1) is the quality evidence valid and available? No sealed
    result gives "not measured" and the verdict is "not yet". (2) Does the quality gate
    pass? (3) Is the release record complete? missing: the release lines still blank
    (packaging, cost, licence). A valid failed quality gate is "don't ship" even while
    release lines are blank (an inferior experiment need not be finished to be dropped);
    "ship" needs a passed gate, a clean sealed set and no blank lines."""
    q, qwhy = quality_gate(control, candidate, rule)
    if not sealed_clean:
        missing = list(missing) + ["sealed set reopened"]
    e, ewhy = ("complete", []) if not missing else ("incomplete", list(missing))
    overall = "don't ship" if q == "don't ship" else ("ship" if q == "passes" and e == "complete" else "not yet")
    return {"quality": (q, qwhy), "evidence": (e, ewhy), "verdict": overall}
