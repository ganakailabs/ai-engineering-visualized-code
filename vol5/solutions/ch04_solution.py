"""Chapter 4 exercise: Change the salt.

Deal the same groups with the salt `northwind-v1` instead of `northwind-v0`. The
default in `vol5/splits.py` is not edited: the salt is passed in.

Predict first: do the box sizes change, does the sealed hash change, and do any leaks
appear? The grouping does not depend on the salt; the order of dealing does.
"""
import _path  # noqa: F401

from lab import REGRESSION_IDS
from splits import grouped_split, groups, leaks, seal
from tickets import load_tickets

tickets = load_tickets()
BOXES = ("train", "dev", "regression", "sealed")


def deal(salt):
    split, exact, close = grouped_split(tickets, REGRESSION_IDS, salt=salt)
    sizes = {b: sum(1 for v in split.values() if v == b) for b in BOXES}
    ids = {i for i, v in split.items() if v == "sealed"}
    return split, sizes, seal(tickets, ids), exact + close


s0, sizes0, hash0, links0 = deal("northwind-v0")
s1, sizes1, hash1, links1 = deal("northwind-v1")
for salt, sizes, h, split in (("northwind-v0", sizes0, hash0, s0), ("northwind-v1", sizes1, hash1, s1)):
    print(f"{salt}: " + " ".join(f"{b}={sizes[b]}" for b in BOXES)
          + f"  sealed hash {h}  leaks {leaks(split, tickets) or 'none'}")

assert leaks(s0, tickets) == [] and leaks(s1, tickets) == []        # no leaks either way
assert groups(tickets, links0) == groups(tickets, links1)           # same groups
assert {i for i, v in s0.items() if v == "regression"} == {i for i, v in s1.items() if v == "regression"}
assert sizes0 != sizes1 and hash0 != hash1                           # order of dealing moved
assert sum(sizes0.values()) == sum(sizes1.values()) == len(tickets)
print("Same groups, same regression box, no leaks; the dealing changed, so a new sealed hash must go in the ledger.")
print("ch04 solution: OK")
