"""Chapter 6 exercise: Fewer layers.

After your first recorded run, train again with `--num-layers 4` and nothing else changed.
This script compares two run folders and prints the three things you predicted: peak
memory, training time and the dev score.

    python3 vol5/solutions/ch06_solution.py                 # check the recorded run, then self-test
    python3 vol5/solutions/ch06_solution.py RUN_A RUN_B     # compare two run-record folders

On the Mac, the second run is: RUN=layers4 NUM_LAYERS=4 bash mac/03_train.sh, then
RUN=layers4 bash mac/04_eval_adapter.sh. The first run stays untouched in run-records/.

A run folder holds train-1b-v0.meta, train-1b-v0.log (the /usr/bin/time -l output) and
candidate-1b-dev.score.txt, as written by mac/03_train.sh and mac/04_eval_adapter.sh.
Only one run is recorded in this edition, so no second-run numbers appear here: the self-test
uses a synthetic fixture to check the comparison logic, and says so.
"""
import _path  # noqa: F401

import os
import re
import sys
import tempfile
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
RECORDED = os.path.join(os.path.dirname(HERE), "mac", "run-records")


def flags(command):
    """{flag: value} for a command line, so two runs can be diffed flag by flag."""
    parts, out, i = command.split(), {}, 0
    while i < len(parts):
        if parts[i].startswith("--"):
            nxt = parts[i + 1] if i + 1 < len(parts) and not parts[i + 1].startswith("--") else True
            out[parts[i]] = nxt
            i += 2 if nxt is not True else 1
        else:
            i += 1
    return out


def read_run(folder):
    meta = open(os.path.join(folder, "train-1b-v0.meta"), encoding="utf-8").read()
    log = open(os.path.join(folder, "train-1b-v0.log"), encoding="utf-8").read()
    score = open(os.path.join(folder, "candidate-1b-dev.score.txt"), encoding="utf-8").read()
    command = re.search(r"^command: (.+)$", meta, re.M).group(1)
    wall = float(re.search(r"^\s*([\d.]+)\s+real", log, re.M).group(1))
    rss = int(re.search(r"^\s*(\d+)\s+maximum resident set size", log, re.M).group(1))
    peak = int(re.search(r"^\s*(\d+)\s+peak memory footprint", log, re.M).group(1))
    acc = re.search(r"candidate dev: n=(\d+) right=(\d+)", score)
    return {"flags": flags(command), "wall_s": wall, "max_rss": rss, "peak_footprint": peak,
            "dev_right": int(acc.group(2)), "dev_n": int(acc.group(1))}


# Flags that name where output goes, not what was trained: a second run needs its own folder.
OUTPUT_ONLY = {"--adapter-path"}


def compare(a, b):
    diff = {k for k in set(a["flags"]) | set(b["flags"])
            if k not in OUTPUT_ONLY and a["flags"].get(k) != b["flags"].get(k)}
    return diff


def show(name, r):
    print(f"{name}: --num-layers={r['flags'].get('--num-layers', '(default)')} "
          f"time={r['wall_s']:.2f}s peak footprint={r['peak_footprint'] / 2**30:.3f} GiB "
          f"dev {r['dev_right']}/{r['dev_n']}")


def write_fixture(folder, num_layers, wall, peak, right):
    os.makedirs(folder)
    cmd = ("mlx_lm.lora --model m --train --data d --iters 600 --batch-size 1 --mask-prompt "
           "--adapter-path a" + (f"-layers{num_layers}" if num_layers else "") + " --seed 42"
           + (f" --num-layers {num_layers}" if num_layers else ""))
    open(os.path.join(folder, "train-1b-v0.meta"), "w").write(f"command: {cmd}\n")
    open(os.path.join(folder, "train-1b-v0.log"), "w").write(
        f"      {wall} real\n          {peak - 1}  maximum resident set size\n          {peak}  peak memory footprint\n")
    open(os.path.join(folder, "candidate-1b-dev.score.txt"), "w").write(f"candidate dev: n=9 right={right} acc=x\n")


if len(sys.argv) == 3:
    a, b = read_run(sys.argv[1]), read_run(sys.argv[2])
    show("run A", a)
    show("run B", b)
    diff = compare(a, b)
    print("flags that differ:", sorted(diff) or "none")
    assert diff == {"--num-layers"}, "only --num-layers may differ for this exercise (--adapter-path may differ: it is an output folder)"
    print("ch06 solution: OK")
    sys.exit(0)

rec = read_run(RECORDED)
show("recorded run", rec)
assert "--num-layers" not in rec["flags"] and rec["dev_n"] == 9
with tempfile.TemporaryDirectory() as d:
    write_fixture(os.path.join(d, "a"), None, 100.0, 3 * 2**30, 9)
    write_fixture(os.path.join(d, "b"), 4, 80.0, 2 * 2**30, 8)
    fa, fb = read_run(os.path.join(d, "a")), read_run(os.path.join(d, "b"))
    assert compare(fa, fb) == {"--num-layers"}
    write_fixture(os.path.join(d, "c"), 4, 80.0, 2 * 2**30, 8)
    os.remove(os.path.join(d, "c", "train-1b-v0.meta"))
    write_fixture(os.path.join(d, "e"), 4, 80.0, 2 * 2**30, 8)
    fe = read_run(os.path.join(d, "e"))
    fe["flags"]["--iters"] = "300"
    assert compare(fa, fe) == {"--num-layers", "--iters"}      # a second changed flag is caught
print("self-test on a synthetic fixture passed (format check only; those numbers are not measurements).")
print("No second run is recorded in this edition. On the Mac, from vol5/mac, run "
      "'RUN=layers4 NUM_LAYERS=4 bash 03_train.sh' and 'RUN=layers4 bash 04_eval_adapter.sh', then pass "
      "run-records and run-records/layers4 to this script.")
print("ch06 solution: OK")
