"""Run every Vol 5 exercise solution, each in its own process. Ends with 'all passed'.

    python3 run_solutions.py        # from vol5/

Stdlib only, no network, no model. Each solution ends with its own 'chNN solution: OK'
line and works on temporary copies: it does not edit the shipped data, scripts or run records.
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOL = os.path.join(HERE, "solutions")
failed = []
for name in sorted(f for f in os.listdir(SOL) if f.startswith("ch") and f.endswith("_solution.py")):
    print(f"===== solutions/{name} =====", flush=True)
    p = subprocess.run([sys.executable, os.path.join(SOL, name)], cwd=HERE, capture_output=True, text=True)
    print(p.stdout + p.stderr, end="")
    if p.returncode != 0 or not p.stdout.rstrip().endswith(f"{name[:4]} solution: OK"):
        failed.append(name)
print(f"\nFAILED: {', '.join(failed)}" if failed else "\nall passed")
sys.exit(1 if failed else 0)
