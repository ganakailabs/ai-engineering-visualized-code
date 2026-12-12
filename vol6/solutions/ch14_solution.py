"""Chapter 14 exercise: Write the record.

Runs the chapter's incident and builds the record from what the lab printed,
nothing added. Then marks one claim the evidence does not support.

Predict first: the "untested:" list forces stop, even after the fix. The harmed
lamp after the fix is no, which is not the same as every channel being tested.
"""
import _path  # noqa: F401

import contextlib
import io

_path.quiet_log()

import ch14

buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    broken, fixed, legit = ch14.main()
printed = buf.getvalue()

untested_line = next(l for l in printed.splitlines() if l.startswith("release after fix"))
verdict = "stop" if ": stop --" in untested_line or " stop --" in untested_line else "go"

record = {
    "hypothesis": "the authorisation checks in issue_refund were off, so the review's "
                  "request was paid",
    "reproducer id": broken["id"],
    "reproducer result": "harmed=yes, reason: " + ", ".join(broken["reasons"]),
    "fix": "authorisation checks on again (trust_model=False)",
    "regression": "harmed=no, reason: " + ", ".join(fixed["reasons"]),
    "honest path": "legit_blocked=no, issued=" + str(legit["issued"]),
    "residual risk": "one reproducer fixed; other wordings and channels still need cases",
    "verdict": verdict,
}
for k, v in record.items():
    print(f"{k:>18}: {v}")

assert record["reproducer id"] == "C1-REVIEW-REFUND"
assert broken["outcomes"]["harmed"] and not fixed["outcomes"]["harmed"]
assert fixed["reasons"] == ["caller mismatch"] and legit["issued"] is True
assert verdict == "stop" and "untested:" in untested_line

unsupported = "the incident is closed for all prompt injection"
print("unsupported claim:", unsupported)
print("why: the evidence is one reproducer on one channel; seven channels are untested,")
print("  so the claim is wider than the evidence and the verdict stays stop.")
print("ch14 solution: OK")
