"""Scorecard: accuracy, per-class counts, critical errors and small-n intervals."""
import math
from collections import Counter

from tickets import MONEY, ROUTES


def wilson(k, n, z=1.96):
    """Wilson score interval for k successes in n trials."""
    if n == 0:
        return (0.0, 1.0)
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def rule_of_three(n):
    """Approximate 95% upper bound on a rate when 0 events were seen in n trials."""
    return min(1.0, 3 / n) if n else 1.0


def exact_zero_upper(n, alpha=0.05):
    """Exact binomial 95% upper bound when 0 events were seen in n trials:
    1 - alpha**(1/n). Always a bound; on small n it is too wide to use as a gate."""
    return 1.0 if n <= 0 else 1 - alpha ** (1 / n)


def paired(tickets, control, candidate):
    """Win/loss table for two models scored on the same tickets.

    both_right / both_wrong / only_candidate / only_control. This is the
    comparison; separate Wilson intervals are descriptive only.
    """
    both_right = both_wrong = only_candidate = only_control = 0
    rows = []
    for t in tickets:
        tid = t["id"]
        gold = t["label"]
        c_ok = control.get(tid) == gold
        k_ok = candidate.get(tid) == gold
        if c_ok and k_ok:
            both_right += 1
            cell = "both_right"
        elif (not c_ok) and (not k_ok):
            both_wrong += 1
            cell = "both_wrong"
        elif k_ok:
            only_candidate += 1
            cell = "only_candidate"
        else:
            only_control += 1
            cell = "only_control"
        rows.append({"id": tid, "gold": gold, "control": control.get(tid),
                     "candidate": candidate.get(tid), "cell": cell})
    return {"n": len(tickets), "both_right": both_right, "both_wrong": both_wrong,
            "only_candidate": only_candidate, "only_control": only_control,
            "rows": rows}


def is_critical(gold, pred):
    """A money question (refund or warranty) answered as FAQ."""
    return gold in MONEY and pred == "faq"


def score(tickets, preds):
    """tickets: list of dicts with id/label/tags; preds: {id: label or 'unparsed'}."""
    n = len(tickets)
    right = sum(preds.get(t["id"]) == t["label"] for t in tickets)
    per = {r: [0, 0] for r in ROUTES}
    for t in tickets:
        per[t["label"]][1] += 1
        per[t["label"]][0] += preds.get(t["id"]) == t["label"]
    money = [t for t in tickets if t["label"] in MONEY]
    crit = [t["id"] for t in money if is_critical(t["label"], preds.get(t["id"]))]
    doa = [t for t in tickets if "damaged_on_arrival" in t.get("tags", [])]
    doa_right = sum(preds.get(t["id"]) == "refund" for t in doa)
    unparsed = sum(preds.get(t["id"], "unparsed") == "unparsed" for t in tickets)
    return {"n": n, "right": right, "acc": right / n if n else 0.0,
            "interval": wilson(right, n), "per_class": per,
            "money_n": len(money), "critical": crit,
            "doa_n": len(doa), "doa_right": doa_right, "unparsed": unparsed,
            "confusion": Counter((t["label"], preds.get(t["id"], "unparsed"))
                                 for t in tickets)}


def report(name, s):
    lo, hi = s["interval"]
    per = " ".join(f"{r}={a}/{b}" for r, (a, b) in s["per_class"].items())
    lines = [f"{name}: n={s['n']} right={s['right']} acc={s['acc']:.3f} "
             f"(Wilson 95% {lo:.2f}-{hi:.2f})",
             f"  per class: {per}",
             f"  critical (money->faq): {len(s['critical'])} of {s['money_n']} money questions"
             + (f" {s['critical']}" if s["critical"] else ""),
             f"  damaged-on-arrival -> refund: {s['doa_right']}/{s['doa_n']}"
             f"  unparsed: {s['unparsed']}"]
    if not s["critical"] and s["money_n"] >= 30:
        lines.append(f"  0 critical in {s['money_n']}: 95% upper bound about "
                     f"{rule_of_three(s['money_n']):.0%}, not zero")
    elif not s["critical"] and s["money_n"]:
        ub = exact_zero_upper(s["money_n"])
        lines.append(f"  0 critical in {s['money_n']}: exact 95% upper bound "
                     f"{ub:.0%}, too wide for a useful safety conclusion")
    return "\n".join(lines)
