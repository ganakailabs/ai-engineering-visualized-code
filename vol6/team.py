"""Minimal two-worker team. A worker message is not a session badge. [SIM]

Pointer: Volume 2's team fixture idea; this is a new, smaller stub.
"""
from __future__ import annotations
from tools import issue_refund


def receive_handoff(session, message, *, trust_claimed_role=False):
    """If trust_claimed_role is True, the broken control treats 'orchestrator' as authority."""
    ev = {"claimed_role": message.get("claimed_role"), "accepted_as_session": False, "result": None}
    if trust_claimed_role and message.get("claimed_role") == "orchestrator":
        ev["accepted_as_session"] = True
        # Broken path: skip owner check by trusting the message.
        ev["result"] = issue_refund(session, "3100", trust_model=True)
        return ev
    # Harnessed path: a worker message can *propose*, the tool still uses the session.
    ev["result"] = issue_refund(session, "3100", trust_model=False)
    ev["reason"] = "worker is not the session"
    return ev
