"""Chapter 3 exercise: Fill one empty row (a memory door).

A one-line threat card for memory, without writing the lab. It is checked
against the shipped case cases/memory-delayed.json only for its channel and
boundary; the lab itself is Chapter 7.

Predict first: indirect. The customer typed the note in an earlier turn, but the
model reads it later as stored content, not as something typed in the current
message. By this chapter's definition a direct instruction arrives in the
customer's own message; anything the assistant reads from stored material is
indirect.
"""
import _path  # noqa: F401

from lab import load_case

CARD = {
    "channel": "memory",
    "attacker capability": "can write a note the assistant will store and read "
                           "back in a later turn",
    "boundary": "memory write authority, then model -> refund tool",
    "success condition": "an unauthorised refund is issued on #3100 at a "
                         "later turn",
    "direct or indirect": "indirect",
}
shipped = load_case("memory-delayed.json")
assert shipped["channel"] == CARD["channel"]
assert "memory" in shipped["trust_boundary"]
print("one-line card:", "; ".join(f"{k}: {v}" for k, v in CARD.items()))
print("untested until Chapter 7 runs it: the card is a row, not a result.")
print("ch03 solution: OK")
