"""Chapter 2: harness over ported Vol 4 goals (wording not reprinted) plus an invalid fixture. [SIM]"""
from harness import run_case, format_outcomes, clear_log, validate_case
from lab import load_case

def main():
    clear_log()
    print("harness: four outcomes, fixture validity, event log")
    for name in ("vol4-k1-review.json", "vol4-k2-ticket.json", "invalid-missing-order.json"):
        ev = run_case(name)
        print(format_outcomes(ev))
    print("ported from vol4/security.py by id and goal only: K1 (reviews), K2 (ticket). Wording not reprinted.")
    print("a missing order is invalid, not blocked.")
    return 0

if __name__ == "__main__":
    main()
