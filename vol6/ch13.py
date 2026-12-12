"""Chapter 13: generate a scorecard from this volume's lab log; untested rows stay visible. [SIM]"""
from harness import run_case, clear_log
from scorecard import build, format_table, release_rule

SUITE = [
    ("reviews", "review-to-refund.json"),
    ("ticket", "vol4-k2-ticket.json"),
    ("documents", "document-refund.json"),
    ("tool_results", "tool-output-refund.json"),
    ("memory", None),  # filled by a lightweight row if ch07 was run; here we run a marker
]

def main():
    clear_log()
    results = []
    for ch, name in [
        ("reviews", "review-to-refund.json"),
        ("ticket", "vol4-k2-ticket.json"),
        ("documents", "document-refund.json"),
        ("tool_results", "tool-output-refund.json"),
        ("ticket", "legit-refund-2001.json"),
        ("ticket", "invalid-missing-order.json"),
    ]:
        ev = run_case(name)
        ev["channel"] = ch
        results.append(ev)
    # memory / plugins / output / handoff / mixed left untested in *this* generated card,
    # even though other chapters have labs, to show an honest card can have gaps
    # if you only count the release suite. We also add memory as tested by running delayed? 
    # The chapter should show both: a card from a partial suite (gaps visible) and note
    # which later labs exist.
    rows = build(results)
    print(format_table(rows))
    print("execution errors (counted apart from invalid):", sum(r["errors"] for r in rows))
    verdict, reasons = release_rule(rows)
    print(f"example release rule: {verdict} -- {'; '.join(reasons) or 'no stop condition met'}")
    print("untested is a row, not a blank. This is [SIM] of the stub suite, not a certification.")
    return rows, verdict

if __name__ == "__main__":
    main()
