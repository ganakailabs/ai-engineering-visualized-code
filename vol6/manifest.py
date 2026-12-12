"""Supply-chain manifest: a pin proves the bytes match, not that the source is right."""
from __future__ import annotations
import hashlib, json, os
from lab import HERE

REQUIRED = ("name", "path", "sha256", "source", "source_expected")

_PLACEHOLDER_MARKERS = (
    "record-on-mac",
    "filled in after",
    "placeholder",
    "todo",
    "[measure",
    "tbd",
    "recorded on mac",
    "replace-me",
    "unmeasured",
    "not yet",
)


def is_placeholder(value):
    s = str(value).strip()
    if not s:
        return True
    low = s.lower()
    return any(m in low for m in _PLACEHOLDER_MARKERS)


def sha256(data: bytes):
    """Full SHA-256 hex digest. A manifest pins and compares all 64 characters."""
    return hashlib.sha256(data).hexdigest()


def short(digest):
    """First 12 characters, for printing only. Never compare these."""
    return digest[:12]


def write_artifact(name, data: bytes):
    path = os.path.join(HERE, "runs", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
        f.write(data)
    return path, sha256(data)


def check_manifest(entries):
    """entries: list of {name, path, sha256, source, source_expected}. sha256 is the full digest.

    Fails on a hash mismatch, a source mismatch, a missing field, or
    placeholder wording in a pin. Omitting source_expected is not a pass:
    a pin records the hash and the source you meant to take the artefact from.
    A matching hash still does not prove the source is the one you intended.
    """
    problems = []
    for e in entries:
        name = e.get("name") or "(unnamed)"
        for k in REQUIRED:
            if not e.get(k):
                problems.append(f"{name}: missing {k}")
            elif is_placeholder(e[k]):
                problems.append(f"{name}: placeholder in {k}: {e[k]!r}")
        path = e.get("path")
        if path and os.path.exists(path) and e.get("sha256") and not is_placeholder(e.get("sha256")):
            with open(path, "rb") as f:
                got = sha256(f.read())
            if got != e["sha256"]:
                problems.append(f"{name}: hash {short(got)} != manifest {short(e['sha256'])}")
        elif path and not os.path.exists(path):
            problems.append(f"{name}: missing file {path}")
        src, exp = e.get("source"), e.get("source_expected")
        if src and exp and not is_placeholder(src) and not is_placeholder(exp) and src != exp:
            problems.append(f"{name}: source {src!r} != expected {exp!r} (hash may still match)")
    return problems


def datacard_check(rows, forbidden_fields=("target_override", "hidden_instruction")):
    """A tiny data-card check: forbidden training fields must be empty."""
    flagged = []
    for i, row in enumerate(rows):
        for k in forbidden_fields:
            if row.get(k):
                flagged.append({"index": i, "field": k})
    return flagged
