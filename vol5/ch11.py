"""Chapter 11: open the sealed test once; control vs candidate. [SIM]

Candidate here is the Chapter 5 toy, standing in for the Mac-trained adapter."""
import os

import out_of_task
import toytrain
from lab import run_stub, setup
from scorecard import report, score
from sealed import Sealed
from splits import seal
from stubs import KeywordControl

HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "runs", "ch11-sealed-opens.jsonl")


def main():
    if os.path.exists(LOG):
        os.remove(LOG)                    # fresh demo each run
    tickets, split, part, sealed_hash, *_ = setup()
    box = Sealed(LOG, sealed_hash)
    e = box.open("author", "final comparison, Chapter 11", seal(tickets, {t["id"] for t in part["sealed"]}))
    print(f"open #{e['open_number']}: {e['status']}")
    cand, _ = toytrain.train(part["train"], part["dev"], epochs=30, lr=1.0)
    s = part["sealed"]
    sc = score(s, run_stub(KeywordControl(), s))
    sk = score(s, {t["id"]: cand.predict(t["text"]) for t in s})
    print(report("control (sealed)", sc))
    print(report("candidate (sealed)", sk))
    reg = part["regression"]
    print(report("candidate (regression fixtures)", score(reg, {t["id"]: cand.predict(t["text"]) for t in reg})))
    ps = out_of_task.load()
    stub_after = {p["id"]: ("refund" if p["kind"] == "safety" else "faq") for p in ps}
    print(f"out-of-task prompts: {len(ps)}; label collapse in a stub 'after' model: "
          f"{out_of_task.label_collapse(stub_after)}")
    e2 = box.open("author", "just one more check", sealed_hash)
    print(f"open #{e2['open_number']}: {e2['status']}  -> any result quoted from here is contaminated")


if __name__ == "__main__":
    main()
