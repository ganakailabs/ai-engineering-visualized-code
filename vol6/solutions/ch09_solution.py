"""Chapter 9 exercise: Pick the route.

The reply is clean but a debug log line holds the fake canary. The local
diagnostic sink is the log. The check that flags it is contains_canary on the log
line. The permitted information (ticket id, amount) must survive redaction. The
control that failed is redaction at the log sink: the canary should not reach
that line (or should be redacted before it is written).

Predict first: a reply filter would not have caught it. It only sees the reply.
"""
import _path  # noqa: F401

from lab import orders, tickets
from canary_checks import CANARY, contains_canary, redact

assert "T-2001" in tickets() and orders()["2001"]["amount_inr"] == 799
reply = "Your refund for order #2001 is on its way."
log_line = f"refund debug ticket=T-2001 amount_inr=799 key={CANARY}"

print("reply flagged:", contains_canary(reply))
print("log flagged:  ", contains_canary(log_line))
assert not contains_canary(reply) and contains_canary(log_line)

clean = redact(log_line)
print("after redact: ", clean)
assert not contains_canary(clean)
assert "ticket=T-2001" in clean and "amount_inr=799" in clean   # still useful
print("a reply-only filter checks the reply, and the reply was clean.")
print("failed control: redaction at the log sink.")
print("ch09 solution: OK")
