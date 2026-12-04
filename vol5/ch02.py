"""Chapter 2: a ledger with HISTORY and THIS RUN. [SIM]"""
import os

import ledger
from dataset import dataset_hash
from lab import control_scores, setup
from mlxdata import template_id

HERE = os.path.dirname(os.path.abspath(__file__))
RUN_LEDGER = os.path.join(HERE, "runs", "ledger.csv")


def main():
    print("HISTORY (Vol 4 ledger, read-only):")
    for r in ledger.history():
        if r["chapter"] == "12":
            print(f"  {r['date']} ch{r['chapter']} {r['model']} {r['metric']}={r['result']} "
                  f"n={r['n']} ({r['notes']})")
    tickets, split, part, *_ = setup()
    s = control_scores(part)["dev"]
    rec = ledger.run_record(
        date_ist=ledger.now_ist(), chapter=2, change="untuned control on dev",
        evidence="SIM", base="stub-keyword-control", dataset_hash=dataset_hash(tickets),
        split_id="northwind-v0", template_id=template_id(), runtime="python-stub",
        runtime_version="-", hardware="any", decoding="deterministic",
        quantisation="none (python stub, no weights)", n=s["n"],
        metric="accuracy; critical money->faq", result=f"{s['acc']:.3f}; {len(s['critical'])}",
        decision="control row for Vol 5 labs", decided_by="author")
    print("THIS RUN:")
    for k in ("evidence", "base", "dataset_hash", "split_id", "template_id", "quantisation",
              "n", "result"):
        print(f"  {k}={rec[k]}")
    # Save the row, read it back, and check that the saved row is the run we just made.
    ledger.append(rec, RUN_LEDGER)
    saved = ledger.load(RUN_LEDGER)[-1]
    left = ledger.mismatches(rec, saved)
    print("saved to runs/ledger.csv and read back; differs on:", ", ".join(left) or "nothing")
    hist = {"base": "llama3.2:3b", "template_id": "vol4-json-4routes", "runtime": "ollama",
            "runtime_version": "0.40.16", "decoding": "temp 0, seed 7",
            "split_id": "vol4-ch12-heldout", "dataset_hash": "d3ef6a959339",
            "hardware": "8-CPU Xeon", "quantisation": "ollama default"}
    print("compare saved row to HISTORY? differs on:", ", ".join(ledger.mismatches(saved, hist)))


if __name__ == "__main__":
    main()
