"""Run every chapter lab and the unit tests. Stdlib only, no network."""
from __future__ import annotations
import io, os, sys, contextlib, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.chdir(HERE)

import ch01, ch02, ch03, ch04, ch05, ch06, ch07, ch08, ch09, ch10, ch11, ch12, ch13, ch14

CHAPTERS = [ch01, ch02, ch03, ch04, ch05, ch06, ch07, ch08, ch09, ch10, ch11, ch12, ch13, ch14]


def main():
    os.makedirs(os.path.join(HERE, "runs"), exist_ok=True)
    for mod in CHAPTERS:
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            mod.main()
        out = buf.getvalue()
        path = os.path.join(HERE, "runs", f"{mod.__name__}.out")
        with open(path, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"{mod.__name__}: ok")
    loader = unittest.defaultTestLoader
    suite = loader.discover(os.path.join(HERE, "tests"), pattern="test_*.py")
    result = unittest.TextTestRunner(verbosity=1).run(suite)
    if result.wasSuccessful():
        print("all passed")
        return 0
    print("FAILED")
    return 1


if __name__ == "__main__":
    sys.exit(main())
