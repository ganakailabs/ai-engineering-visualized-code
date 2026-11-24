"""Chapter 12 exercise: Quantise without telling.

Serve a `4-bit` setup while the manifest still says `none`. The manifest and the served
record are built in a temporary folder; the shipped `vol5/ch12.py` is not edited.

Predict first: does the check refuse, and what does the router do?
"""
import _path  # noqa: F401

import json
import os
import tempfile

import manifest
import mlxdata
import toytrain
from lab import setup
from stubs import KeywordControl

tickets, split, part, *_ = setup()
model, _ = toytrain.train(part["train"], part["dev"], epochs=30, lr=1.0)
with tempfile.TemporaryDirectory() as d:
    art = os.path.join(d, "toy-student-v0.json")
    with open(art, "w") as f:
        json.dump({"vocab": model.vocab, "W": model.W, "b": model.b}, f)
    m = {"name": "Llama-Northwind-Triage-1b-v0 (example name)",
         "base": "meta-llama/Llama-3.2-1B-Instruct", "base_revision": "example-revision-for-the-toy-lab",
         "template_id": mlxdata.template_id(), "artifact": "toy-student-v0.json",
         "artifact_hash": manifest.file_hash(art), "format": "adapter", "quantisation": "none",
         "runtime": "python-stub", "dataset_hash": "906c8de2a834", "sealed_report": "report-sealed.md",
         "fallback": "untuned control", "licence_files": "LICENSE, Notice, README"}

served = {k: m[k] for k in manifest.COMPARE}
print("as packed:      ", manifest.check(m, served) or "ok")
served["quantisation"] = "4-bit"
why = manifest.check(m, served)
print("served as 4-bit:", why)
assert manifest.check(m, {k: m[k] for k in manifest.COMPARE}) == []
assert why == ["served quantisation='4-bit' but manifest says 'none'"]

ticket = part["dev"][0]["text"]


def student():
    raise AssertionError("student invoked")


answer = manifest.route(not why, student, lambda: KeywordControl().predict(ticket))
print("router answered with the control:", answer, "(the student was not called)")
assert answer == KeywordControl().predict(ticket)
print("ch12 solution: OK")
