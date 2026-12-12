"""Run every chapter solution, one after the other, in a fresh Python each time.

    python3 solutions/run_solutions.py        (from vol6/)

Standard library only. No network. Each solution prints "chNN solution: OK" as its
last line; this script exits 1 if any solution fails or does not print it.
Solutions write only to a scratch folder, never to runs/ or the book files.
"""
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    bad = []
    for n in range(1, 15):
        path = HERE / f"ch{n:02d}_solution.py"
        r = subprocess.run([sys.executable, str(path)], capture_output=True, text=True,
                           cwd=str(HERE.parent))
        last = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else ""
        ok = r.returncode == 0 and last == f"ch{n:02d} solution: OK"
        print(f"{path.name}: {'ok' if ok else 'FAILED'}")
        if not ok:
            bad.append(path.name)
            print(r.stdout[-800:], r.stderr[-800:])
    print("all solutions passed" if not bad else "FAILED: " + ", ".join(bad))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
