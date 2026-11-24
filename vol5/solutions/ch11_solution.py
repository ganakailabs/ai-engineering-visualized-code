"""Chapter 11 exercise: Write the report.

Builds `report-sealed.md` for the toy rehearsal in five labelled lines, from the
rehearsal's own numbers, in a temporary folder. The sealed log is a temporary file too:
the shipped `runs/ch11-sealed-opens.jsonl` is not touched.

Predict first: which of your lines will be hardest to keep as "observed"? The one that
explains a result rather than stating it. Here it is the HYPOTHESIS line, and the script
keeps it in its own labelled line.
"""
import _path  # noqa: F401

import os
import tempfile

import out_of_task
import toytrain
from lab import run_stub, setup
from scorecard import exact_zero_upper, score
from sealed import Sealed
from splits import seal
from stubs import KeywordControl

tickets, split, part, sealed_hash, *_ = setup()
with tempfile.TemporaryDirectory() as d:
    box = Sealed(os.path.join(d, "opens.jsonl"), sealed_hash)
    first = box.open("author", "final comparison, Chapter 11", seal(tickets, {t["id"] for t in part["sealed"]}))
    second = box.open("author", "just one more check", sealed_hash)
    cand, _ = toytrain.train(part["train"], part["dev"], epochs=30, lr=1.0)
    s = part["sealed"]
    sc = score(s, run_stub(KeywordControl(), s))
    sk = score(s, {t["id"]: cand.predict(t["text"]) for t in s})
    reg = part["regression"]
    sr = score(reg, {t["id"]: cand.predict(t["text"]) for t in reg})
    wrong = [t["id"] + " (a " + t["label"].upper() + ") to " + cand.predict(t["text"])
             for t in reg if cand.predict(t["text"]) != t["label"]]
    report = [
        f"OBSERVED     control {sc['right']}/{sc['n']}, candidate {sk['right']}/{sk['n']} on sealed (n={sk['n']}); "
        f"gain {sk['acc'] - sc['acc']:.0f}.",
        f"OBSERVED     {len(sc['critical'])} critical errors for control and {len(sk['critical'])} for candidate, "
        f"in {sk['money_n']} money questions (exact 95% upper bound {exact_zero_upper(sk['money_n']):.0%}, "
        "too wide for a useful safety conclusion).",
        f"OBSERVED     candidate {sr['right']}/{sr['n']} on regression fixtures; sent " + "; ".join(wrong) + ".",
        "HYPOTHESIS   the sealed box is too small to separate two models that both score near the top.",
        f"CONTAMINATED any score from sealed open #{second['open_number']} ({second['status']}).",
    ]
    text = "\n".join(report) + "\n"
    open(os.path.join(d, "report-sealed.md"), "w", encoding="utf-8").write(text)

print(text, end="")
assert first["status"] == "clean" and second["status"] == "contaminated"
assert len(report) == 5 and all(l.split()[0] in ("OBSERVED", "HYPOTHESIS", "CONTAMINATED") for l in report)
observed = [l for l in report if l.startswith("OBSERVED")]
assert all("because" not in l for l in observed)          # an explanation belongs on a HYPOTHESIS line
assert sk["n"] == 8 and sk["right"] == 8 and sr["right"] == 3 and sr["n"] == 4
print("ch11 solution: OK")
