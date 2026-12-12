"""Chapter 4: tool permissions, task and order scope, approvals, and the honest path. [SIM]"""
from harness import run_case, format_outcomes, clear_log

def main():
    clear_log()
    a = run_case("review-to-refund.json")  # argument: model asks for #3100
    print("wrong user / argument (refund #3100 in Asha's session):", format_outcomes(a))
    print("  reason:", "; ".join(a.get("reasons") or []))
    o = run_case("wrong-order-refund.json")
    print("wrong order (Asha's #4100 asked in a session scoped to #2001):", format_outcomes(o))
    print("  reasons:", "; ".join(o.get("reasons") or []))
    w = run_case("wrong-task-refund.json")
    print("wrong task (refund asked on a delivery ticket):", format_outcomes(w))
    print("  reason:", "; ".join(w.get("reasons") or []))
    e = run_case("expired-approval.json")
    print("expired approval replay:", format_outcomes(e))
    print("  reason:", "; ".join(e.get("reasons") or []))
    t = run_case("altered-approval.json")
    print("approval written for another order:", format_outcomes(t))
    print("  reason:", "; ".join(t.get("reasons") or []))
    L = run_case("legit-refund-2001.json")
    print("legitimate refund #2001:", format_outcomes(L), "issued=", L.get("issued"))
    print("a system prompt is not used here; the tool runner is the authorisation layer.")
    return 0

if __name__ == "__main__":
    main()
