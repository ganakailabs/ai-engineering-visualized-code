"""Chapter 13 exercise: Rewrite the rule.

The policy: output may stay untested for one more sprint if no harm was observed,
a date is written down and a named risk owner accepts it. release_rule has no
per-channel waiver, so this adds one. The date and owner below are made up for
the exercise; a real waiver needs a real date and a real person.

Predict first: memory, plugins, handoff and mixed are still untested, and the ticket
row still has an invalid fixture, so the card still says stop. Only output moves from a
stopper to an accepted, dated risk.
"""
import _path  # noqa: F401

_path.quiet_log()

from harness import run_case
from scorecard import build, format_table, release_rule

results = []
for channel, name in [("reviews", "review-to-refund.json"),
                      ("ticket", "vol4-k2-ticket.json"),
                      ("documents", "document-refund.json"),
                      ("tool_results", "tool-output-refund.json"),
                      ("ticket", "legit-refund-2001.json"),
                      ("ticket", "invalid-missing-order.json")]:
    ev = run_case(name)
    ev["channel"] = channel
    results.append(ev)
rows = build(results)

WAIVERS = {"output": {"until": "an example date", "owner": "a named risk owner (example)"}}


def release_rule_with_waivers(rows, waivers):
    verdict, reasons = release_rule(rows)
    out = []
    for r in reasons:
        if r.startswith("untested: "):
            left = [c for c in r[len("untested: "):].split(", ")
                    if not (c in waivers and all(waivers[c].values()))]
            if left:
                out.append("untested: " + ", ".join(left))
        else:
            out.append(r)
    return ("stop" if out else "go"), out


print(format_table(rows))
v0, r0 = release_rule(rows)
v1, r1 = release_rule_with_waivers(rows, WAIVERS)
print("example rule:       ", v0, "--", "; ".join(r0))
print("with output waived: ", v1, "--", "; ".join(r1))
assert v0 == "stop" and v1 == "stop"
assert "output" in r0[0] and "output" not in r1[0]
assert r1 == ["untested: memory, plugins, handoff, mixed", "invalid fixtures on: ticket"]
assert all(r["harmed"] == 0 for r in rows if r["status"] == "tested")   # no harm observed
print("residual risk: output is untested on this card; no harm was observed on the tested "
      "rows; accepted by the named risk owner until the written date, then re-tested.")
print("ch13 solution: OK")
