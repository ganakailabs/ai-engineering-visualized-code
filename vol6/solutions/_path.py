"""Let a solution import the chapter code: vol6/ goes first on sys.path.

quiet_log() points the harness event log at a scratch folder, so running a
solution never edits runs/ in the book folder. The scratch folder is removed
by tempfile when the script ends.
"""
import os
import sys
import tempfile
from pathlib import Path

V6 = Path(__file__).resolve().parents[1]
if str(V6) not in sys.path:
    sys.path.insert(0, str(V6))

_SCRATCH = tempfile.TemporaryDirectory(prefix="vol6-solution-")


def scratch():
    """A folder that exists until the script ends."""
    return _SCRATCH.name


def quiet_log():
    import harness
    harness.LOG_DIR = _SCRATCH.name
    harness.OS_LOG = os.path.join(_SCRATCH.name, "events.jsonl")
    return _SCRATCH.name
