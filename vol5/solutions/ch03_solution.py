"""Chapter 3 exercise: Write the hard cases.

Three new fictional tickets on the refund/warranty boundary, labelled with the label
guide (data/v0/LABEL_GUIDE.md), added to a COPY of the ticket list in memory. The shipped
tickets.jsonl and review logs are not touched.

Predict first: what happens to the dataset hash, and to the data card's review status?
The example review log (format only, not a real review) is used so the "reviewed" count
is not zero and the change is visible.
"""
import _path  # noqa: F401

import os

import dataset
from tickets import DATA, load_tickets

NEW = [
    # Worked after arrival in working order, then failed: warranty.
    {"id": "X01", "customer": "C90", "thread": "H90", "label": "warranty", "tags": [],
     "text": "The kettle from order #4101 worked fine for five months and now trips the fuse. Can you repair it?"},
    # Arrived broken: the guide says refund, even when the customer says "warranty".
    {"id": "X02", "customer": "C91", "thread": "H91", "label": "refund", "tags": ["damaged_on_arrival"],
     "text": "My toaster from order #4102 was cracked in the box. Is that a warranty claim or can I have my money back?"},
    # Wants money back for a product that works: refund (eligibility is a later policy step).
    {"id": "X03", "customer": "C92", "thread": "H92", "label": "refund", "tags": [],
     "text": "I changed my mind about the lamp in order #4103. How do I get a refund?"},
]

base = load_tickets()
log = dataset.load_review_log(os.path.join(DATA, "examples", "review-log.example.csv"))
mine = base + NEW
assert dataset.validate(mine) == []

h0, h1 = dataset.dataset_hash(base), dataset.dataset_hash(mine)
s0, s1 = dataset.review_status(base, log), dataset.review_status(mine, log)
print(f"dataset hash: {h0} -> {h1}")
print(f"example log: reviewed {s0['reviewed']} -> {s1['reviewed']}, pending {len(s0['pending'])} -> {len(s1['pending'])}")
print([l for l in dataset.data_card(mine, log).splitlines() if "Review status" in l][0])
assert h0 != h1                                    # any new ticket changes the hash
assert s1["reviewed"] == s0["reviewed"]            # new tickets are not reviewed...
assert len(s1["pending"]) == len(s0["pending"]) + 3  # ...until they have both review passes
assert "DRAFT" in dataset.data_card(mine, log)
print("Remember: add a line to the guide if one of your tickets needed a rule it does not have.")
print("ch03 solution: OK")
