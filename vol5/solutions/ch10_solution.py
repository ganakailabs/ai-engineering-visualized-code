"""Chapter 10 exercise: Find the cliff.

Add 3-bit to the widths in `vol5/ch10.py`. The shipped script is not edited: the width
is passed to the same `quant.quantised_copy`.

Predict first: does 3-bit behave like 4-bit or like 2-bit on these 13 tickets?
This is the toy model, not a language model: the toy's answer says nothing about a real
checkpoint.
"""
import _path  # noqa: F401

import quant
import toytrain
from lab import setup
from scorecard import score

tickets, split, part, *_ = setup()
model, _ = toytrain.train(part["train"], part["dev"], epochs=30, lr=1.0)
ev = part["dev"] + part["regression"]
result = {}
for bits in (32, 8, 4, 3, 2):
    m = model if bits == 32 else quant.quantised_copy(model, bits)
    s = score(ev, {t["id"]: m.predict(t["text"]) for t in ev})
    flips = sum(m.predict(t["text"]) != model.predict(t["text"]) for t in ev)
    result[bits] = (s["right"], flips)
    print(f"{bits:>2}-bit weights: {quant.weight_bytes(model, bits):>5} bytes  "
          f"dev+regression {s['right']}/{s['n']}  critical={len(s['critical'])}  "
          f"labels changed vs 32-bit: {flips}")
assert result[3] == result[4]            # 3-bit behaves like 4-bit on these 13 tickets
assert result[2][1] > result[3][1]       # the 2-bit toy is the one that changes labels
print("On this toy and these tickets the cliff sits between 3 and 2 bits.")
print("ch10 solution: OK")
