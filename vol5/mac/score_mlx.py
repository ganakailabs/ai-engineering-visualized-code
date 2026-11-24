"""Score a base model (and optional adapter) on a chat JSONL split. Run on the Mac on 21 November 2026 (see run-records/).

Runs on an Apple Silicon Mac with mlx-lm installed. Uses the tokenizer's chat
template, greedy decoding (mlx-lm's default sampler), and the same strict parser
as the book's scorecard. Every raw reply is kept so the score can be rechecked."""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from parse import parse_label  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--data", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--max-tokens", type=int, default=8)
    a = ap.parse_args()
    from mlx_lm import generate, load
    model, tok = load(a.model, adapter_path=a.adapter)
    rows = [json.loads(x) for x in open(a.data) if x.strip()]
    right, t0 = 0, time.time()
    with open(a.out, "w") as f:
        for i, r in enumerate(rows):
            msgs, gold = r["messages"][:-1], r["messages"][-1]["content"]
            prompt = tok.apply_chat_template(msgs, add_generation_prompt=True)
            raw = generate(model, tok, prompt=prompt, max_tokens=a.max_tokens)
            pred = parse_label(raw)
            right += pred == gold
            f.write(json.dumps({"row": i, "gold": gold, "pred": pred, "raw": raw}) + "\n")
    print(f"model={a.model} adapter={a.adapter} n={len(rows)} right={right} "
          f"wall_s={time.time() - t0:.1f} (greedy, max_tokens={a.max_tokens})")


if __name__ == "__main__":
    main()
