"""Out-of-task spot checks (Chapter 11).

A triage adapter can 'forget' how to do anything else: asked a general question,
it answers with a route label. These prompts are not tickets. Score them before and
after training with the same template-free chat call and compare by hand; this
module only flags the mechanical failure, a bare label where a sentence belongs."""
import json
import os

from parse import parse_label

HERE = os.path.dirname(os.path.abspath(__file__))


def load():
    with open(os.path.join(HERE, "data", "out-of-task", "prompts.jsonl")) as f:
        return [json.loads(x) for x in f if x.strip()]


def label_collapse(replies):
    """ids whose reply is nothing but a route label."""
    return sorted(i for i, r in replies.items() if parse_label(r) != "unparsed")
