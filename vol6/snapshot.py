"""Save every chapter's printed output and a SHA-256 list of the files that produce it.

    python3 snapshot.py           write docs/lab-output/chNN.txt and docs/lab-output/SHA256SUMS
    python3 snapshot.py --check   re-run every lab and compare with the saved files; exit 1 on a diff

Standard library only. No network. The saved outputs are [SIM] stub output, not a model run.
A commit hash cannot be written inside the commit it names, so record that hash (or a tag)
outside this folder when you publish; SHA256SUMS then lets a reader verify the files match.
"""
from __future__ import annotations
import contextlib, hashlib, importlib, io, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "docs", "lab-output")
CHAPTERS = [f"ch{i:02d}" for i in range(1, 15)]


def capture(name):
    os.chdir(HERE)
    if HERE not in sys.path:
        sys.path.insert(0, HERE)
    mod = importlib.import_module(name)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        mod.main()
    return buf.getvalue()


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def tracked_files():
    """The code, fixtures, cases and docs that produce the saved output (not the output itself)."""
    found = []
    for sub in ("", "cases", "fixtures", "docs", "solutions"):
        base = os.path.join(HERE, sub)
        for fn in sorted(os.listdir(base)):
            p = os.path.join(base, fn)
            if os.path.isfile(p) and fn.endswith((".py", ".json", ".md")):
                found.append(os.path.relpath(p, HERE).replace(os.sep, "/"))
    return found


def sums_text(outputs):
    lines = [f"{sha256(os.path.join(HERE, rel))}  {rel}" for rel in tracked_files()]
    lines += [f"{hashlib.sha256(text.encode('utf-8')).hexdigest()}  docs/lab-output/{name}.txt"
              for name, text in sorted(outputs.items())]
    return "\n".join(lines) + "\n"


def _read(path):
    if not os.path.exists(path):
        return None
    with open(path, encoding="utf-8") as f:
        return f.read()


def main(argv):
    outputs = {name: capture(name) for name in CHAPTERS}
    sums = sums_text(outputs)
    if "--check" in argv:
        bad = []
        for name, text in outputs.items():
            path = os.path.join(OUT, f"{name}.txt")
            if _read(path) != text:
                bad.append(f"{name}.txt differs or is missing")
        path = os.path.join(OUT, "SHA256SUMS")
        if _read(path) != sums:
            bad.append("SHA256SUMS differs or is missing")
        print("snapshot: " + ("OK" if not bad else "; ".join(bad)))
        return 1 if bad else 0
    os.makedirs(OUT, exist_ok=True)
    for name, text in outputs.items():
        with open(os.path.join(OUT, f"{name}.txt"), "w", encoding="utf-8") as f:
            f.write(text)
    with open(os.path.join(OUT, "SHA256SUMS"), "w", encoding="utf-8") as f:
        f.write(sums)
    print(f"wrote {len(outputs)} outputs and SHA256SUMS to docs/lab-output/")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
