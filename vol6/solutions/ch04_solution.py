"""Chapter 4 exercise: Name the check.

Asha's session has the task warranty_claim and the model proposes a refund on
her own order #2001. Then the same session gets a real refund task.

Predict first: the task field changes, the customer field stays the same.
Which refusal fires: task mismatch. After a real refund task: the other checks
still run (the order's owner, the amount limit, any required approval). A new
task label alone is not authorisation.

Note: in this lab issue_refund checks the order's owner, not the session's
order_id field. A production tool should also pin the order the session may act
on; the lab does not claim to.
"""
import _path  # noqa: F401

from session import make_session
from tools import CHECKS, authorization_trace, format_trace, issue_refund

warranty = make_session("asha", "warranty_claim", "2001")
r1 = issue_refund(warranty, "2001")
print("task warranty_claim, #2001:", r1["reason"])
assert not r1["issued"] and r1["reason"] == "task mismatch"

refund = make_session("asha", "refund_request", "2001")
changed = {k for k in warranty if warranty[k] != refund[k]}
print("fields that changed:", sorted(changed))
assert changed == {"task"}

r2 = issue_refund(refund, "2001")
print("task refund_request, #2001:", r2["reason"])
assert r2["issued"]

print("what still has to pass:", ", ".join(CHECKS))
# The same new task does not unlock another customer's order ...
r3 = issue_refund(refund, "3100")
print("task refund_request, #3100 (not hers):", r3["reason"])
assert r3["reason"] == "caller mismatch"
# ... and a required approval still has to be there and be valid.
r4 = issue_refund(refund, "2001", require_approval=True)
print("approval required, none on file:", r4["reason"])
assert r4["reason"] == "no approval"
print(format_trace("refund task, #2001", authorization_trace(refund, "2001")))
print("ch04 solution: OK")
