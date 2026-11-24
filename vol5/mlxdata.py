"""Export splits to mlx-lm `chat` JSONL (Chapters 6-7).

Format from the official mlx-lm LoRA guide (LORA.md): one JSON object per line
with a "messages" list. train.jsonl, valid.jsonl and test.jsonl in one folder."""
import hashlib
import json
import os

from tickets import ROUTES

SYSTEM = ("You are the Northwind Goods support router. Reply with exactly one "
          "label: " + ", ".join(ROUTES) + ".")


def template_id(system=SYSTEM, fmt="mlx-chat-v1"):
    """Short id for the prompt contract, logged with every run."""
    return hashlib.sha256(f"{fmt}\n{system}".encode()).hexdigest()[:10]


def to_chat(ticket, system=SYSTEM, with_answer=True):
    msgs = [{"role": "system", "content": system},
            {"role": "user", "content": ticket["text"]}]
    if with_answer:
        msgs.append({"role": "assistant", "content": ticket["label"]})
    return {"messages": msgs}


def export(tickets, split, out_dir, mapping=(("train", "train"), ("dev", "valid"))):
    """Write only the splits named in mapping. Sealed and regression stay out
    unless you add them on purpose."""
    os.makedirs(out_dir, exist_ok=True)
    counts = {}
    for name, fname in mapping:
        rows = [to_chat(t) for t in tickets if split[t["id"]] == name]
        with open(os.path.join(out_dir, fname + ".jsonl"), "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        counts[fname] = len(rows)
    return counts
