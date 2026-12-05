"""Chapter 12: a release manifest, a serving check and a fallback. [SIM artifact]"""
import json
import os

import manifest
import mlxdata
import toytrain
from lab import setup
from stubs import KeywordControl

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    tickets, split, part, *_ = setup()
    model, _ = toytrain.train(part["train"], part["dev"], epochs=30, lr=1.0)
    art = os.path.join(HERE, "runs", "toy-student-v0.json")
    with open(art, "w") as f:
        json.dump({"vocab": model.vocab, "W": model.W, "b": model.b}, f)
    # Toy-lab values only. A Mac release fills revision, runtime and hashes
    # from the measured run; placeholders must not pass check().
    m = {"name": "Llama-Northwind-Triage-1b-v0 (example name)",
         "base": "meta-llama/Llama-3.2-1B-Instruct", "base_revision": "not-yet-downloaded",
         "template_id": mlxdata.template_id(), "artifact": "runs/toy-student-v0.json",
         "artifact_hash": manifest.file_hash(art), "format": "adapter",
         "quantisation": "none", "runtime": "python-stub",
         "dataset_hash": "906c8de2a834", "sealed_report": "runs/report-sealed.md",
         "fallback": "untuned control", "licence_files": "LICENSE, Notice, README"}
    manifest.save(m, os.path.join(HERE, "runs", "release-manifest.example.json"))
    good = {k: m[k] for k in manifest.COMPARE}
    bad = dict(good, template_id=mlxdata.template_id("Classify this ticket."))
    print("draft manifest:", manifest.check(m, good) or "ok")
    m_blank = dict(m, base_revision="(revision filled in after the Mac download)")
    print("placeholder wording still blocked:",
          manifest.check(m_blank, dict(good, base_revision=m_blank["base_revision"])))
    m_ok = dict(m, base_revision="example-revision-for-the-toy-lab")
    good_ok = dict(good, base_revision=m_ok["base_revision"])
    print("serve as packed:", manifest.check(m_ok, good_ok) or "ok")
    why = manifest.check(m_ok, dict(good_ok, template_id=bad["template_id"]))
    print("serve with another template:", why)
    ticket = part["dev"][0]["text"]
    failed = bool(why)
    print("route with failed check ->",
          manifest.route(not failed,
                         lambda: (_ for _ in ()).throw(AssertionError("student invoked")),
                         lambda: KeywordControl().predict(ticket)),
          "(control answered; student was not called)")


if __name__ == "__main__":
    main()
