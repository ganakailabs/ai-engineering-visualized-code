"""Print the one-page threat model fields."""
from __future__ import annotations
import os, re
from lab import DOCS

PATH = os.path.join(DOCS, "threat-model.md")


def sections(text=None):
    text = text or open(PATH, encoding="utf-8").read()
    parts = re.split(r"\n## ", text)
    out = {}
    for i, p in enumerate(parts):
        if i == 0:
            out["title"] = p.splitlines()[0].lstrip("# ").strip()
            continue
        name, _, body = p.partition("\n")
        out[name.strip()] = body.strip()
    return out


def assets_named():
    s = sections().get("Assets", "")
    names = []
    for line in s.splitlines():
        if line.startswith("|") and "Asset" not in line and "---" not in line:
            names.append(line.split("|")[1].strip())
    return names
