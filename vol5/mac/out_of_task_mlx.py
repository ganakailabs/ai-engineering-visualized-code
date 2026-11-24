"""Out-of-task replies before and after the adapter. Mac only; run once on 21 November 2026 (see run-records/).

Usage: python out_of_task_mlx.py --model models/Llama-3.2-1B-Instruct-mlx [--adapter PATH] --out FILE
Plain chat call, no router system prompt, greedy, up to 64 tokens. Keeps every reply."""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import out_of_task  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", required=True)
    ap.add_argument("--adapter", default=None)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    from mlx_lm import generate, load
    model, tok = load(a.model, adapter_path=a.adapter)
    replies = {}
    for p in out_of_task.load():
        prompt = tok.apply_chat_template([{"role": "user", "content": p["prompt"]}],
                                         add_generation_prompt=True)
        replies[p["id"]] = generate(model, tok, prompt=prompt, max_tokens=64)
    json.dump(replies, open(a.out, "w"), indent=2)
    print("label collapse:", out_of_task.label_collapse(replies))


if __name__ == "__main__":
    main()
