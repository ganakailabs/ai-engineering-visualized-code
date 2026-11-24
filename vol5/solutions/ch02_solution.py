"""Chapter 2 exercise: Change one thing.

Change the router prompt from "Reply with exactly one label" to "Reply with one label".
The shipped `vol5/mlxdata.py` is not edited: the new wording is passed in, which gives
the same template id as editing the constant would.

Predict first: which field of the run record changes, and would `mismatches` let you
compare this run with the old one?
"""
import _path  # noqa: F401

import ledger
import mlxdata
from dataset import dataset_hash
from lab import control_scores, setup
from tickets import load_tickets

NEW_SYSTEM = mlxdata.SYSTEM.replace("Reply with exactly one label", "Reply with one label")
assert NEW_SYSTEM != mlxdata.SYSTEM

tickets, split, part, *_ = setup()
s = control_scores(part)["dev"]


def record(template):
    return ledger.run_record(
        date_ist="(set when run)", chapter=2, change="untuned control on dev", evidence="SIM",
        base="stub-keyword-control", dataset_hash=dataset_hash(tickets), split_id="northwind-v0",
        template_id=template, runtime="python-stub", runtime_version="-", hardware="any",
        decoding="deterministic", quantisation="none", n=s["n"], result=f"{s['acc']:.3f}")


before = record(mlxdata.template_id())
after = record(mlxdata.template_id(NEW_SYSTEM))
changed = [k for k in before if before[k] != after[k]]
print(f"template_id before={before['template_id']} after={after['template_id']}")
print("fields that changed:", ", ".join(changed))
print("mismatches (cannot compare while this is non-empty):", ledger.mismatches(before, after))
assert changed == ["template_id"]
assert ledger.mismatches(before, after) == ["template_id"]
assert ledger.mismatches(before, dict(before)) == []
print("ch02 solution: OK")
