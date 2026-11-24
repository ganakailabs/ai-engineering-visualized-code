"""Chapter 1 exercise: Add a fifth route.

Northwind wants a fifth route, `cancel`, for orders not yet shipped. This writes the
five-route task card into a temporary folder (the shipped card is not touched), checks
it is still gradable, and finds which existing labelled tickets would move.

Predict first: which existing label loses tickets to `cancel`, and does the critical
line change? The code answers the first part from the fixtures. The second part is a
judgement the card must answer in writing, so the script prints the line for you to read.
"""
import _path  # noqa: F401

import os
import re
import tempfile

import taskcard
from tickets import DATA, load_tickets

old_md = open(os.path.join(DATA, "v0", "task-card.md"), encoding="utf-8").read()
new_md = re.sub(r"(\*\*Labels:\*\*).*", r"\1 delivery, refund, warranty, faq, cancel", old_md)
assert new_md != old_md

with tempfile.TemporaryDirectory() as d:
    path = os.path.join(d, "task-card-five-routes.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write(new_md)
    card = taskcard.parse(open(path, encoding="utf-8").read())
old = taskcard.parse(old_md)

why = taskcard.check(card)
labels = [x.strip() for x in card["Labels"].split(",")]
print(f"five-route card: {'gradable' if not why else 'NOT gradable: ' + '; '.join(why)}")
print("labels:", ", ".join(labels))
assert not why and labels[-1] == "cancel" and len(labels) == 5

# Which labelled tickets are really "cancel this order, it has not shipped"?
NOT_SHIPPED = re.compile(r"cancel|(hasn't|has not|not) (been )?shipped|not shipped", re.I)
moves = [t for t in load_tickets() if NOT_SHIPPED.search(t["text"])]
for t in moves:
    print(f"  {t['id']}: {t['label']} -> cancel?  {t['text']}")
assert [(t["id"], t["label"]) for t in moves] == [("T014", "delivery")]
print("label that loses tickets: delivery. T014 is the one fixture on the boundary: whether it moves is a labelling decision the guide must state.")

print("critical line before:", old["Critical errors"])
print("critical line after: ", card["Critical errors"])
assert card["Critical errors"] == old["Critical errors"]   # the line is unchanged until you write a new one
print("Decide in writing: is a cancel request sent to faq a critical error? "
      "A card that answers that is a complete answer.")
print("ch01 solution: OK")
