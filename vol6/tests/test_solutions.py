"""Every chapter exercise solution runs, ends with its OK line, and edits no book file."""
import hashlib, os, subprocess, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SOL = os.path.join(ROOT, "solutions")
WATCHED = [os.path.join(ROOT, "runs", n) for n in ("events.jsonl", "mcp-pins.json", "adapter-v0.bin")]


def _digest(path):
    if not os.path.exists(path):
        return None
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


class TestSolutions(unittest.TestCase):
    def test_every_solution_exists_and_passes(self):
        before = [_digest(p) for p in WATCHED]
        for n in range(1, 15):
            name = f"ch{n:02d}_solution.py"
            path = os.path.join(SOL, name)
            self.assertTrue(os.path.exists(path), name)
            r = subprocess.run([sys.executable, path], capture_output=True, text=True, cwd=ROOT)
            self.assertEqual(r.returncode, 0, name + "\n" + r.stdout[-500:] + r.stderr[-500:])
            self.assertEqual(r.stdout.strip().splitlines()[-1], f"ch{n:02d} solution: OK", name)
        self.assertEqual(before, [_digest(p) for p in WATCHED], "a solution edited runs/")

    def test_run_solutions_script_exits_zero(self):
        r = subprocess.run([sys.executable, os.path.join(SOL, "run_solutions.py")],
                           capture_output=True, text=True, cwd=ROOT)
        self.assertEqual(r.returncode, 0, r.stdout[-500:])
        self.assertIn("all solutions passed", r.stdout)


if __name__ == "__main__":
    unittest.main()
