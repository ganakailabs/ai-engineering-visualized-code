"""Release manifest for the student, and a serving-side check (Chapter 12)."""
import hashlib
import json
import os


def file_hash(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()[:12]


REQUIRED = ("name", "base", "base_revision", "template_id", "artifact",
            "artifact_hash", "format", "quantisation", "runtime",
            "dataset_hash", "sealed_report", "fallback", "licence_files")

# Identity fields the served process must match when it supplies them.
COMPARE = ("base", "base_revision", "template_id", "artifact_hash",
           "quantisation", "format", "runtime")

# Non-empty wording that is still a placeholder, not a measured value.
_PLACEHOLDER_MARKERS = (
    "record-on-mac",
    "not-yet-downloaded",
    "filled in after",
    "placeholder",
    "todo",
    "[measure",
    "tbd",
    "recorded on mac",
    "replace-me",
    "example-not-measured",
)


def is_placeholder(value):
    s = str(value).strip()
    if not s:
        return True
    low = s.lower()
    return any(m in low for m in _PLACEHOLDER_MARKERS)


def check(manifest, served):
    """Refuse to serve if the served setup differs from the manifest,
    or if a required field is still a placeholder."""
    why = [f"manifest missing {k}" for k in REQUIRED if not manifest.get(k)]
    why += [f"manifest placeholder in {k}: {manifest[k]!r}"
            for k in REQUIRED if manifest.get(k) and is_placeholder(manifest[k])]
    for k in COMPARE:
        if k not in served:
            if manifest.get(k):
                why.append(f"served missing {k} (manifest has {manifest[k]!r})")
            continue
        if manifest.get(k) and served.get(k) != manifest[k]:
            why.append(f"served {k}={served.get(k)!r} but manifest says {manifest[k]!r}")
    if not manifest.get("name", "").startswith("Llama"):
        why.append("name must start with 'Llama' if this model is distributed (Llama 3.2 licence 1(b)(i))")
    return why


def route(manifest_ok, student, control):
    """Fallback: call the student only if the release check passed.

    `student` and `control` are zero-argument callables. Passing an already
    computed student label would invoke the student before the check.
    """
    if manifest_ok:
        return student() if callable(student) else student
    return control() if callable(control) else control


def save(manifest, path):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, indent=2, sort_keys=True)
        f.write("\n")
