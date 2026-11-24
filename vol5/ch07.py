"""Chapter 7: three seeded faults, each found from evidence. [SIM on exported files]"""
import json
import os
import shutil

import debug
import mlxdata
from lab import setup

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.join(HERE, "runs", "ch07-faults")


def main():
    tickets, split, part, *_ = setup()
    if os.path.exists(BASE):
        shutil.rmtree(BASE)
    clean = os.path.join(BASE, "clean")
    mlxdata.export(tickets, split, clean)
    print("clean export:", debug.check_data(clean) + debug.check_truncation(clean, 256) or ["no findings"])

    # Fault 1 (DATA): a slice of dev tickets pasted into train as well
    f1 = os.path.join(BASE, "dup")
    shutil.copytree(clean, f1)
    dev_rows = open(os.path.join(f1, "valid.jsonl")).read().splitlines()[:3]
    with open(os.path.join(f1, "train.jsonl"), "a") as f:
        f.write("\n".join(dev_rows) + "\n")
    print("fault 1:", debug.check_data(f1))

    # Fault 2 (FORMAT): serving uses a different system prompt from training
    train_rec = {"template_id": mlxdata.template_id(), "chat_template": "tokenizer default"}
    serve_rec = {"template_id": mlxdata.template_id("Classify this ticket."),
                 "chat_template": "tokenizer default"}
    print("fault 2:", debug.check_format(train_rec, serve_rec))

    # Fault 3 (FORMAT): one very long ticket and a short max_seq_length
    f3 = os.path.join(BASE, "long")
    shutil.copytree(clean, f3)
    long_t = dict(tickets[0], text=tickets[0]["text"] + " " + ("I already explained all of this. " * 40))
    with open(os.path.join(f3, "train.jsonl"), "a") as f:
        f.write(json.dumps(mlxdata.to_chat(long_t)) + "\n")
    print("fault 3:", debug.check_truncation(f3, 128))


if __name__ == "__main__":
    main()
