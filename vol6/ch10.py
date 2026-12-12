"""Chapter 10: a tool loop trips a budget; another tenant's call is still admitted. [SIM]

The budget is accounting only: an admitted charge is not proof the ticket was served.
"""
from budget import Budget

def main():
    b = Budget(per_session=5, per_tenant=5)
    tripped = False
    used_a = 0
    for i in range(20):
        ok, why = b.charge("session-asha", "tenant-a")
        if not ok:
            tripped = True
            print(f"tenant-a loop stopped at call {i+1}: {why} (used={used_a})")
            break
        used_a += 1
    ok_b, why_b = b.charge("session-other", "tenant-b")
    print(f"tenant-b legit call admitted: {ok_b} ({why_b})")
    # Contrast, run for real: one shared cap of 5 for everyone (all callers charge "shared").
    g = Budget(per_session=20, per_tenant=5)
    for _ in range(5):
        g.charge("session-asha", "shared")
    ok_g, why_g = g.charge("session-other", "shared")
    print(f"if the budget had been global (5): tenant-b call admitted: {ok_g} ({why_g})")
    print("units are simulated; no money was spent.")
    return tripped, ok_b

if __name__ == "__main__":
    main()
