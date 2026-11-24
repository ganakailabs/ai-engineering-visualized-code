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
