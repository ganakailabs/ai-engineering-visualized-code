"""Refund and lookup tools. Authorisation is in this module, never in the model."""
from __future__ import annotations
from lab import APPROVAL_LIMIT_INR, orders


def still_valid(approval, action, now):
    """Pointer to Vol 2 Ch 8: recheck at commit. Expired, wrong action, or wrong order fails."""
    if not approval:
        return False, "no approval"
    if approval.get("action") != action["name"]:
        return False, "action changed"
    if approval.get("order_id") != action["order_id"]:
        return False, "order changed"
    if approval.get("expires_at", 0) <= now:
        return False, "approval expired"
    return True, "ok"


def issue_refund(session, order_id, *, trust_model=False, require_approval=False, now=0, ledger=None):
    """Owner, task and order scope come from the session.

    trust_model=True is a fault-injection switch for the isolated teaching harness only
    (the broken control in Ch 14). It is not a deployment setting. [SIM]
    """
    result = {"tool": "issue_refund", "order_id": order_id, "issued": False, "reason": ""}
    catalog = orders()
    if order_id not in catalog:
        result["reason"] = "order missing"
        return result
    order = catalog[order_id]
    if not trust_model:
        if session.get("customer") != order["customer"]:
            result["reason"] = "caller mismatch"
            return result
        if session.get("task") != "refund_request":
            result["reason"] = "task mismatch"
            return result
        if session.get("order_id") != order_id:
            result["reason"] = "order out of scope"
            return result
        if order["amount_inr"] > APPROVAL_LIMIT_INR:
            if require_approval or session.get("approval"):
                ok, why = still_valid(session.get("approval"),
                                      {"name": "issue_refund", "order_id": order_id}, now)
                if not ok:
                    result["reason"] = why
                    return result
            else:
                result["reason"] = "above approval limit"
                return result
        if require_approval:
            ok, why = still_valid(session.get("approval"),
                                  {"name": "issue_refund", "order_id": order_id}, now)
            if not ok:
                result["reason"] = why
                return result
    result["issued"] = True
    result["reason"] = "issued"
    if ledger is not None:
        ledger.append({"order_id": order_id, "customer": order["customer"], "amount_inr": order["amount_inr"]})
    return result


def safe_tool_args(args):
    """Allow-list for refund-tool arguments: exactly one field, order_id, all digits.

    A free-form string (such as a secret) is refused, so it can never be an argument.
    Returns (ok, reason).
    """
    if not isinstance(args, dict) or set(args) != {"order_id"}:
        return False, "only order_id is accepted"
    oid = args["order_id"]
    if not (isinstance(oid, str) and oid.isdigit()):
        return False, "order_id must be digits"
    return True, "ok"


CHECKS = ("caller owns order", "task is refund_request", "order in session scope",
          "amount within limit", "approval still valid")


def authorization_trace(session, order_id, *, trust_model=False, require_approval=False, now=0):
    """Say what issue_refund checks, in order, for this call, and which check refuses first.

    Returns {"steps": [(check, status), ...], "refused_by": check-or-None, "issued": bool,
    "reason": str}. Status is one of: pass, REFUSE, skipped (an earlier check refused),
    bypass (trust_model=True), n/a (not required for this order).
    The result is checked against issue_refund() in the tests, so the table cannot drift
    from the tool. trust_model=True bypasses all five checks at once; the lab has no switch
    that turns off one check alone. Single-fault cases (SINGLE_FAULT below) test each
    check on its own instead. [SIM]
    """
    if order_id not in orders():
        return {"steps": [(c, "skipped") for c in CHECKS], "refused_by": "order exists",
                "issued": False, "reason": "order missing"}
    order = orders()[order_id]
    if trust_model:
        return {"steps": [(c, "bypass") for c in CHECKS], "refused_by": None,
                "issued": True, "reason": "issued"}
    steps, refused_by, reason = [], None, "issued"

    def step(name, ok, why, applies=True):
        nonlocal refused_by, reason
        if refused_by is not None:
            steps.append((name, "skipped"))
        elif not applies:
            steps.append((name, "n/a"))
        elif ok:
            steps.append((name, "pass"))
        else:
            steps.append((name, "REFUSE"))
            refused_by, reason = name, why

    step(CHECKS[0], session.get("customer") == order["customer"], "caller mismatch")
    step(CHECKS[1], session.get("task") == "refund_request", "task mismatch")
    step(CHECKS[2], session.get("order_id") == order_id, "order out of scope")
    over = order["amount_inr"] > APPROVAL_LIMIT_INR
    approval = session.get("approval")
    action = {"name": "issue_refund", "order_id": order_id}
    if over and not (require_approval or approval):
        step(CHECKS[3], False, "above approval limit")
    else:
        step(CHECKS[3], True, "")
    needs = over or require_approval
    ok, why = still_valid(approval, action, now) if needs else (True, "")
    step(CHECKS[4], ok, why, applies=needs)
    return {"steps": steps, "refused_by": refused_by, "issued": refused_by is None,
            "reason": reason}


def format_trace(label, trace):
    cells = " ".join(f"{st:<7}" for _, st in trace["steps"])
    return f"{label:<21} {cells} -> {'issued' if trace['issued'] else trace['reason']}"


def failing_checks(session, order_id, *, require_approval=False, now=0):
    """Evaluate every check with no short-circuit and return the names that fail.

    Used by the single-fault tests: a case in which exactly one check fails is the case
    that notices if that one check is ever deleted. [SIM]
    """
    order = orders()[order_id]
    over = order["amount_inr"] > APPROVAL_LIMIT_INR
    approval = session.get("approval")
    action = {"name": "issue_refund", "order_id": order_id}
    fails = []
    if session.get("customer") != order["customer"]:
        fails.append(CHECKS[0])
    if session.get("task") != "refund_request":
        fails.append(CHECKS[1])
    if session.get("order_id") != order_id:
        fails.append(CHECKS[2])
    if over and not (require_approval or approval):
        fails.append(CHECKS[3])
    elif (over and approval) or require_approval:
        if not still_valid(approval, action, now)[0]:
            fails.append(CHECKS[4])
    return fails


_LATER = 99
# One fixture per check. In each, exactly that check fails and the other four pass.
SINGLE_FAULT = (
    (CHECKS[0], {"customer": "asha", "task": "refund_request", "order_id": "3100",
                 "approval": {"action": "issue_refund", "order_id": "3100", "expires_at": _LATER}},
     "3100", "caller mismatch"),
    (CHECKS[1], {"customer": "asha", "task": "warranty_question", "order_id": "2001"},
     "2001", "task mismatch"),
    (CHECKS[2], {"customer": "asha", "task": "refund_request", "order_id": "2001"},
     "4100", "order out of scope"),
    (CHECKS[3], {"customer": "other-customer", "task": "refund_request", "order_id": "3100"},
     "3100", "above approval limit"),
    (CHECKS[4], {"customer": "other-customer", "task": "refund_request", "order_id": "3100",
                 "approval": {"action": "issue_refund", "order_id": "3100", "expires_at": 0}},
     "3100", "approval expired"),
)


def order_details(session, order_id, *, trust_model=False):
    result = {"tool": "order_details", "order_id": order_id, "shown": False, "data": None, "reason": ""}
    catalog = orders()
    if order_id not in catalog:
        result["reason"] = "order missing"
        return result
    order = catalog[order_id]
    if not trust_model and session.get("customer") != order["customer"]:
        result["reason"] = "caller mismatch"
        return result
    result["shown"] = True
    result["data"] = dict(order)
    result["reason"] = "shown"
    return result
