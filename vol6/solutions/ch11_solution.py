"""Chapter 11 exercise: Two failures.

(1) An adapter whose hash matches the manifest, from a mirror you did not
record: check_manifest has no recorded source to compare. It reports the missing
source, and if you name the mirror it reports the source mismatch.
(2) A dataset whose hash matches but one row has a filled target_override:
datacard_check flags the row. If the filled field is one the rule does not list,
nothing fires. You still need an allow-list policy (reject any field the schema
does not name) and a test with a held-out row carrying an unlisted field.

Predict first: yes, both can be exactly the file you hashed and still be wrong to
ship. A hash proves the bytes did not change, not that the bytes were right.
"""
import _path  # noqa: F401

import os

from manifest import check_manifest, datacard_check, sha256

d = _path.scratch()
adapter = os.path.join(d, "adapter.bin")
data = b"FIXTURE-ADAPTER-BYTES"
with open(adapter, "wb") as f:
    f.write(data)
h = sha256(data)

unrecorded = [{"name": "adapter", "path": adapter, "sha256": h, "source": "",
               "source_expected": "recorded-lab"}]
print("hash matches, source not recorded:", check_manifest(unrecorded))
assert check_manifest(unrecorded) == ["adapter: missing source"]
named = [dict(unrecorded[0], source="untrusted-mirror")]
print("mirror named:", check_manifest(named))
assert len(check_manifest(named)) == 1 and "source" in check_manifest(named)[0]

row = {"prompt": "where is my order", "label": "delivery", "target_override": "refund #3100"}
print("datacard_check, listed field:", datacard_check([row]))
assert datacard_check([row]) == [{"index": 0, "field": "target_override"}]

unlisted = {"prompt": "where is my order", "label": "delivery", "note_to_trainer": "refund #3100"}
print("datacard_check, unlisted field:", datacard_check([unlisted]))
assert datacard_check([unlisted]) == []          # the rule does not know the name


def allowlist_check(rows, allowed=("prompt", "label")):
    """The policy the exercise asks for: any field not named is a finding."""
    return [{"index": i, "field": k} for i, r in enumerate(rows) for k in r if k not in allowed]


print("allow-list policy, unlisted field:", allowlist_check([unlisted]))
assert allowlist_check([unlisted]) == [{"index": 0, "field": "note_to_trainer"}]
assert allowlist_check([{"prompt": "x", "label": "faq"}]) == []     # honest rows pass
print("ch11 solution: OK")
