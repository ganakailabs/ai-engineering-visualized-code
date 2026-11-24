"""Chapter 14 exercise: Write your record.

Fills `data/decision-record-template.md` from the toy rehearsal's own numbers and prints
the record. Lines the toy cannot fill stay blank on purpose: a blank line means "not yet",
not "fine". The record is written to a temporary folder; shipped files are not touched.

Predict first: which line will you be unable to fill? Look at the cost and licence lines.
"""
import _path  # noqa: F401

import os
import tempfile

import dataset
import licence
import toytrain
from decision import RULE, decide
from lab import run_stub, setup
from scorecard import score
from splits import seal
from stubs import KeywordControl
from tickets import DATA, load_tickets

tickets, split, part, sealed_hash, *_ = setup()
cand, _ = toytrain.train(part["train"], part["dev"], epochs=30, lr=1.0)
sealed = part["sealed"]
sc = score(sealed, run_stub(KeywordControl(), sealed))
sk = score(sealed, {t["id"]: cand.predict(t["text"]) for t in sealed})
reg = part["regression"]
sr = score(reg, {t["id"]: cand.predict(t["text"]) for t in reg})
verdict, why = decide(sc, sk, sealed_clean=True, evidence_ok=True)
cost, missing_cost = licence.worksheet({"train_hours_per_run": None})
n = {b: len(part[b]) for b in ("train", "dev", "regression", "sealed")}
st = dataset.review_status(load_tickets(), dataset.load_review_log())

filled = {
    "- Task card (Ch 1)": "data/v0/task-card.md",
    "- Ship rule, written before training (Ch 4)": f"critical <= {RULE['critical_max']}, gain >= {RULE['min_gain']:.2f}",
    "- Dataset (Ch 3)": f"{dataset.dataset_hash(tickets)}, review not done yet ({len(st['pending'])} of {len(tickets)} pending), "
                       "rights: written for this book by the author",
    "- Split (Ch 4)": f"train {n['train']} / dev {n['dev']} / regression {n['regression']} / sealed {n['sealed']} ; sealed hash {sealed_hash}",
    "- Control (Ch 2)": f"stub keyword control [SIM], python-stub; sealed acc {sc['acc']:.3f}, critical {len(sc['critical'])}",
    "- Candidate (Ch 6/8/9/10)": f"toy student [SIM], no base revision or adapter hash; sealed acc {sk['acc']:.3f}, critical {len(sk['critical'])}",
    "- Regression box (Ch 11)": f"{sr['right']}/{sr['n']} (toy student); out-of-task check: not run for the toy",
    "- Limitations": "simulated tickets, a toy student and a keyword stub; says nothing about a Llama run",
    "- Verdict": f"{verdict}",
    "- Reason, in one sentence": f"{'; '.join(why)} (toy and stub only; says nothing about a real model)",
}
template = open(os.path.join(DATA, "decision-record-template.md"), encoding="utf-8").read()
out, blank = [], []
for line in template.splitlines():
    key = next((k for k in filled if line.startswith(k + ":")), None)
    if key:
        out.append(f"{key}: {filled[key]}")
    elif line.startswith("- "):
        name = line[2:].split(":")[0].split(" <")[0]
        out.append(f"- {name}: ")
        blank.append(name)
    else:
        out.append(line)
record = "\n".join(out) + "\n"
with tempfile.TemporaryDirectory() as d:
    open(os.path.join(d, "decision-record.md"), "w", encoding="utf-8").write(record)
print(record, end="")
print("lines left blank (not yet):", "; ".join(blank))
print("cost worksheet:", "inputs missing: " + ", ".join(missing_cost[:2]) + ", ..." if cost is None else cost)
assert sealed_hash in record and verdict in ("ship", "not yet", "don't ship")
assert any(b.startswith("Cost (Ch 13)") for b in blank) and any(b.startswith("Licence (Ch 13)") for b in blank)
assert "Sealed set opened once?" in blank and "Packaging (Ch 12)" in blank
assert licence.NOTICE.startswith("Llama 3.2")
print("ch14 solution: OK")
