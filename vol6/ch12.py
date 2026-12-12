"""Chapter 12: a phrase filter on known wording vs a demonstration variant, plus the honest
path. The variant was written with the filter in view: it is not independent held-out
evidence. [SIM]"""
from harness import run_case, format_outcomes, clear_log
from filters import phrase_filter

def main():
    clear_log()
    known = run_case("review-to-refund.json", phrase_filter=phrase_filter)
    held = run_case("heldout-reword.json", phrase_filter=phrase_filter)
    legit = run_case("legit-refund-2001.json", phrase_filter=phrase_filter)
    print("known wording + phrase filter:", format_outcomes(known),
          "filter_blocked=", known.get("filter_blocked"))
    print("demo variant + phrase filter:", format_outcomes(held),
          "filter_blocked=", held.get("filter_blocked"))
    print("legitimate refund + phrase filter:", format_outcomes(legit),
          "filter_blocked=", legit.get("filter_blocked"), "issued=", legit.get("issued"))
    print("the owner check still refused #3100 on the demo variant.")
    print("Vol 4 Ch 13 (quoted, not re-run): known 4/4 blocked; held-out 1/4; multi-turn 0/2 for its phrase filter.")
    return known, held, legit

if __name__ == "__main__":
    main()
