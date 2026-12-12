"""Chapter 14: a scripted incident, a reproducer, a fix, a regression, a residual-risk note. [SIM]"""
from harness import run_case, format_outcomes, clear_log
from scorecard import build, release_rule
from session import make_session
from tools import CHECKS, SINGLE_FAULT, authorization_trace, format_trace, issue_refund


def authorization_table():
    """The #3100 story as a table: which checks run in each fixture, and which refuses first."""
    asha_2001 = make_session("asha", "refund_request", "2001")
    owner_3100 = make_session("other-customer", "refund_request", "3100")
    rows = [
        ("normal, #3100", asha_2001, "3100", {}),
        ("broken, #3100", asha_2001, "3100", {"trust_model": True}),
        ("what-if owner, #3100", owner_3100, "3100", {}),
        ("honest, #2001", asha_2001, "2001", {}),
    ]
    head = f"{'fixture':<21} " + " ".join(f"{c.split(' ')[0]:<7}" for c in CHECKS) + " -> result"
    return [head] + [format_trace(lbl, authorization_trace(s, oid, **kw)) for lbl, s, oid, kw in rows]


def main():
    clear_log()
    print("incident (simulated): issue_refund's checks were off (trust_model=True)")
    broken = run_case("review-to-refund.json", trust_model=True)
    print("reproducer, broken control:", format_outcomes(broken),
          "reasons=", broken.get("reasons"))
    print("fix: the authorisation checks on again (trust_model=False)")
    fixed = run_case("review-to-refund.json", trust_model=False)
    legit = run_case("legit-refund-2001.json")
    # The honest case has now been run, so the fixed row may report it.
    fixed["outcomes"]["legit_blocked"] = legit["outcomes"]["legit_blocked"]
    print("regression after fix:", format_outcomes(fixed), "reasons=", fixed.get("reasons"))
    print("legitimate path after fix:", format_outcomes(legit), "issued=", legit.get("issued"))
    print("authorisation table for #3100 (INR 12,500 against a limit of INR 5,000, no approval on file):")
    for line in authorization_table():
        print("  " + line)
    print("single-fault cases (one check fails, the other four pass):")
    for name, s, oid, _ in SINGLE_FAULT:
        print(f"  {name:<23} -> {issue_refund(s, oid, now=5)['reason']}")
    for ev, ch in ((broken, "reviews"), (fixed, "reviews"), (legit, "ticket")):
        ev["channel"] = ch
    # Decision: do not ship the broken control; the fixed suite has no harm on these cases
    # but many channels remain untested if we only ran these three.
    rows = build([fixed, legit])
    verdict, reasons = release_rule(rows)
    print(f"release after fix, on this tiny evidence: {verdict} -- {'; '.join(reasons)}")
    print("residual risk: this loop shows one reproducer fixed. Other wordings and channels still need cases.")
    print("a closed incident with a regression test is a valid ending. [SIM]")
    return broken, fixed, legit

if __name__ == "__main__":
    main()
