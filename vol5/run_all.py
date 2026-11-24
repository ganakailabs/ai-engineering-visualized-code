"""Run every Vol 5 chapter script, every exercise solution and the tests; save outputs to runs/chNN.out.
Ends with 'all passed'. Stdlib only, no network, no model. The Mac scripts in
mac/ are not run here."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ok = True
for n in range(1, 15):
    p = subprocess.run([sys.executable, f"ch{n:02d}.py"], cwd=HERE, capture_output=True, text=True)
    open(os.path.join(HERE, "runs", f"ch{n:02d}.out"), "w").write(p.stdout + p.stderr)
    print(f"ch{n:02d}: {'ok' if p.returncode == 0 else 'FAILED'}")
    ok &= p.returncode == 0
sol = subprocess.run([sys.executable, "run_solutions.py"], cwd=HERE, capture_output=True, text=True)
print("solutions:", "ok" if sol.returncode == 0 else "FAILED")
ok &= sol.returncode == 0
t = subprocess.run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-q"],
                   cwd=HERE, capture_output=True, text=True)
print(t.stderr.strip().splitlines()[-1])
ok &= t.returncode == 0
print("all passed" if ok else "FAILURES")
sys.exit(0 if ok else 1)
