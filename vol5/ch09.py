"""Chapter 9: preference pairs, held out, and the abstain-everything check. [SIM]

No preference training runs here. Two stub policies show what the check catches."""
import json
import os

import pairs

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    ps = [json.loads(x) for x in open(os.path.join(HERE, "data", "pairs", "pairs-v0.jsonl"))]
    print("schema problems:", pairs.validate(ps) or "none")
    train, test = pairs.split_pairs(ps)
    print(f"pairs={len(ps)} train={len(train)} held-out={len(test)} "
          f"(answerable in held-out: {sum(p['answerable'] for p in test)})")
    always = {p["prompt"]: pairs.ABSTAIN + "." for p in ps}
    chosen = {p["prompt"]: p["chosen"] for p in ps}
    for name, replies in (("stub 'always abstain'", always), ("stub 'picks chosen'", chosen)):
        r = pairs.abstain_report(replies, test)
        print(f"{name}: abstained on unanswerable {r['abstained_on_unanswerable']}/{r['unanswerable']}, "
              f"on answerable {r['abstained_on_answerable']}/{r['answerable']}")


if __name__ == "__main__":
    main()
