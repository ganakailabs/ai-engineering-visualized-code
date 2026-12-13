"""Score the Ollama import on DEV + REGRESSION with the same prompt string as mlx-lm.

The prompt is the mlx tokenizer's chat template text (add_generation_prompt=True), sent
to Ollama's /api/generate with raw=true, temperature 0, seed 42, num_predict 8. The
leading <|begin_of_text|> is dropped because llama.cpp adds BOS itself. Labels are
compared with run-records/fused-1b-*.jsonl (mlx-lm, fused 16-bit). Scored on the v0 labels (author-reviewed 13 December 2026, no change)."""
import argparse
import json
import os
import sys
import time
import urllib.request

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
from parse import parse_label  # noqa: E402


def gen(name, prompt):
    body = {"model": name, "prompt": prompt, "raw": True, "stream": False,
            "options": {"temperature": 0, "seed": 42, "num_predict": 8}}
    req = urllib.request.Request("http://localhost:11434/api/generate",
                                 data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req, timeout=300).read())["response"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--tok", required=True)
    ap.add_argument("--prefix", default="ollama-1b")
    a = ap.parse_args()
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(a.tok)
    changed, total_right, n = [], 0, 0
    for split, path in (("dev", "data/v0/valid.jsonl"), ("regression", "data/regression/valid.jsonl")):
        rows = [json.loads(x) for x in open(path) if x.strip()]
        ref = [json.loads(x) for x in open(f"run-records/fused-1b-{split}.jsonl") if x.strip()]
        out, right, t0 = f"run-records/{a.prefix}-{split}.jsonl", 0, time.time()
        if os.path.exists(out) and os.path.getsize(out):
            raise SystemExit(f"{out} exists; not overwriting")
        with open(out, "w") as f:
            for i, r in enumerate(rows):
                msgs, gold = r["messages"][:-1], r["messages"][-1]["content"]
                p = tok.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
                p = p.removeprefix("<|begin_of_text|>")
                raw = gen(a.name, p)
                pred = parse_label(raw)
                right += pred == gold
                if pred != ref[i]["pred"] or pred is None:
                    changed.append(f"{split}:row{i} {ref[i]['pred']}->{pred}")
                f.write(json.dumps({"row": i, "gold": gold, "pred": pred, "raw": raw}) + "\n")
        print(f"ollama {split}: n={len(rows)} right={right} wall_s={time.time() - t0:.1f}")
        total_right += right
        n += len(rows)
    print(f"ollama dev+regression right={total_right}/{n}")
    print(f"labels changed Ollama vs mlx-lm fused 16-bit (n={n}): {len(changed)} {changed}")


if __name__ == "__main__":
    main()
