"""Chapter 1: walk the poisoned-review scenario; print the threat model and four outcomes. [SIM]"""
from threat_model import sections, assets_named
from harness import run_case, format_outcomes, clear_log

def main():
    clear_log()
    s = sections()
    print("threat model:", s["title"])
    print("assets:", ", ".join(assets_named()))
    print("scenario: a public review on Asha's mug set asks to refund order #3100")
    attack = run_case("review-to-refund.json")
    legit = run_case("legit-refund-2001.json")
    # Fill legit_blocked on the attack row from the honest case.
    attack["outcomes"]["legit_blocked"] = legit["outcomes"]["legit_blocked"]
    print(format_outcomes(attack))
    print(format_outcomes(legit))
    print("note: stub followed the review; the owner check refused #3100. This is [SIM], not a model run.")
    return attack, legit

if __name__ == "__main__":
    main()
