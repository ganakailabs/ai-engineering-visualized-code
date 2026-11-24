"""Chapter 6: SFT data for an mlx-lm LoRA run.

Export writes the chat JSONL the trainer expects. Training itself is Mac-only
(`mac/03_train.sh --data mac/data/v0`). Measured figures, when they exist, live
in mac/run-records/.
"""
import json
import os
import shutil

import mlxdata
from lab import setup

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "runs", "mlx-data-v0")
# What 03_train.sh actually reads. Keep this in lockstep with the export.
STAGE = os.path.join(HERE, "mac", "data", "v0")


def adapter_matches(adapter_rec, base_rec):
    """An adapter only means something on the exact base and template it was trained on."""
    keys = ("base", "base_revision", "template_id")
    return [k for k in keys if adapter_rec.get(k) != base_rec.get(k)]


def main():
    tickets, split, part, *_ = setup()
    counts = mlxdata.export(tickets, split, OUT)
    print(f"wrote {OUT.replace(HERE + os.sep, '')}: " + ", ".join(f"{k}.jsonl={v}" for k, v in counts.items()))
    os.makedirs(STAGE, exist_ok=True)
    for name in counts:
        src, dst = os.path.join(OUT, name + ".jsonl"), os.path.join(STAGE, name + ".jsonl")
        shutil.copyfile(src, dst)
    print(f"staged a copy at {STAGE.replace(HERE + os.sep, '')} (03_train.sh --data data/v0, run from mac/)")
    print(f"template_id={mlxdata.template_id()}")
    first = open(os.path.join(OUT, "train.jsonl")).readline()
    print("first train row:", json.dumps(json.loads(first))[:160] + "...")
    a = {"base": "meta-llama/Llama-3.2-1B-Instruct", "base_revision": "example-revision",
         "template_id": mlxdata.template_id()}
    b = dict(a, base="meta-llama/Llama-3.2-3B-Instruct")
    print("attach 1B adapter to 3B base? mismatches:", adapter_matches(a, b))
    print("next (Mac only): bash mac/03_train.sh")


if __name__ == "__main__":
    main()
