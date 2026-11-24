"""Chapter 8 exercise: Skip the review.

Set the review sample to 3 tickets instead of 10 and run the same review. `vol5/ch08.py`
is not edited: the sample size is passed to `teacher.sample`.

Predict first: does the review still find the damaged-on-arrival pattern? The sample is
chosen by a salted hash; it may or may not include a damaged ticket.
"""
import _path  # noqa: F401

import teacher
from lab import setup
from stubs import StubTeacher

tickets, split, part, *_ = setup()
tr = part["train"]
T = StubTeacher()
tl = {t["id"]: T.predict(t) for t in tr}
damaged = [t["id"] for t in tr if "damaged_on_arrival" in t["tags"]]
found = {}
for k in (3, 10):
    samp = teacher.sample(tr, k)
    diffs, pattern = teacher.review(tl, {t["id"]: t["label"] for t in samp})
    has_damaged = [t["id"] for t in samp if t["id"] in damaged]
    found[k] = (len(diffs), has_damaged)
    print(f"sample={k}: disagreements={len(diffs)} damaged-on-arrival tickets in the sample: {has_damaged or 'none'}")
    for (author, tch), n in pattern.items():
        print(f"  author={author} teacher={tch}: {n}")
assert found[3] == (0, [])               # 3 tickets: no damaged ticket drawn, so no pattern shown
assert found[10][0] >= 1 and found[10][1]   # 10 tickets: the damaged ticket is drawn and the pattern appears
print("A sample that small can miss the planted pattern entirely; it is luck of the hash, not evidence of a clean teacher.")
print("ch08 solution: OK")
