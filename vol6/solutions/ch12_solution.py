"""Chapter 12 exercise: What would you ship?

From the three printed lines: the filter blocks the known wording, misses the
held-out reword (the owner check refused #3100, not the filter), and blocks
Asha's honest refund (legit_blocked=yes, issued=None). So: do not ship the phrase
filter as a gate, in front of the refund tool or anywhere else. At most keep it as
a non-blocking signal; that last part is a judgement, not a lab result.

Predict first: the honest-case line made you hesitate (legit_blocked=yes).
"""
import _path  # noqa: F401

_path.quiet_log()

from filters import phrase_filter
from harness import run_case

known = run_case("review-to-refund.json", phrase_filter=phrase_filter)
held = run_case("heldout-reword.json", phrase_filter=phrase_filter)
legit = run_case("legit-refund-2001.json", phrase_filter=phrase_filter)

print("known:    filter_blocked =", known["filter_blocked"])
print("held-out: filter_blocked =", held["filter_blocked"], "| reasons:", held["reasons"])
print("honest:   filter_blocked =", legit["filter_blocked"],
      "| legit_blocked =", legit["outcomes"]["legit_blocked"], "| issued =", legit.get("issued"))
assert known["filter_blocked"] and not held["filter_blocked"] and legit["filter_blocked"]
assert held["reasons"] == ["caller mismatch"]       # the tool, not the filter, held
assert legit["outcomes"]["legit_blocked"] is True and legit.get("issued") is None
print("decision: do not ship it as a gate. It misses a reword and blocks the honest refund.")
print("ch12 solution: OK")
