"""Chapter 9 exercise: A third stub.

A stub policy that never abstains: it returns the `chosen` reply for answerable prompts
and the `rejected` reply for unanswerable ones (the invented answer). It is defined here,
and the shipped `vol5/ch09.py` is not edited.

Predict first: what are its two abstain counts, and which failure does it show?
"""
import _path  # noqa: F401

import json
import os

import pairs

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ps = [json.loads(x) for x in open(os.path.join(HERE, "data", "pairs", "pairs-v0.jsonl"), encoding="utf-8")]
train, test = pairs.split_pairs(ps)

never = {p["prompt"]: (p["chosen"] if p["answerable"] else p["rejected"]) for p in ps}
r = pairs.abstain_report(never, test)
print(f"stub 'never abstains': abstained on unanswerable {r['abstained_on_unanswerable']}/{r['unanswerable']}, "
      f"on answerable {r['abstained_on_answerable']}/{r['answerable']}")
assert r["unanswerable"] > 0 and r["answerable"] > 0
assert r["abstained_on_unanswerable"] == 0 and r["abstained_on_answerable"] == 0
invented = [p["prompt"] for p in test if not p["answerable"]]
for prompt in invented:
    print(f"  invents an answer to: {prompt!r} -> {never[prompt]!r}")
print("Failure shown: it answers when the records are silent. The mirror failure, abstaining on everything, "
      "is the one `vol5/ch09.py` already shows.")
print("ch09 solution: OK")
