# AI Engineering Visualized, Vol 5: companion code (`vol5/`)

Companion code for **AI Engineering Visualized, Volume 5: Fine-Tuning & Small Models**
(review draft of the book). Not tagged yet; the book's printed outputs come
from this folder as of 13 December 2026 (IST).

Two halves:

* **Everywhere (stdlib Python 3.10+, no network, no model):** task card, scorecard,
  ledger, dataset checks, grouped split and sealing, a pure-Python toy trainer,
  mlx-lm data export, debug checks, teacher review, preference pairs, toy
  quantisation, sealed-set log, release manifest, licence checks, decision record.
  `python3 run_all.py` runs every chapter, the tests and the exercise solutions and ends
  with `all passed`; `python3 run_solutions.py` runs only the solutions. **Tested on Linux**
  (Python 3.13.5, 24 Nov 2026).
* **Apple Silicon Mac only (`mac/`):** mlx-lm convert, control scoring, LoRA training,
  adapter scoring, fuse. The runs on an Apple M4 Max are recorded in `mac/run-records/`; their dev and
  regression scores were measured on the v0 labels, which the author review later left unchanged. The
  sealed test was opened once on 13 December 2026 (aggregate numbers only). See `mac/README.md`.

Evidence labels used in the book: **[LIVE]** a real model run, **[SIM]** a deterministic
simulation, **[REC]** a pre-recorded artifact, **[PSEUDO]** illustrative only. Every
script here except `mac/` is [SIM] or tooling: the "control" is a keyword stub, the
"student" is a toy softmax classifier, the "teacher" is a stub with a planted mistake.

## Data

`data/v0/tickets.jsonl`: 48 fictional Northwind tickets written for the book, four
routes (delivery, refund, warranty, faq). **Author-reviewed:** Prateek Singh reviewed
all 48 labels twice (pass 1 on 12 and 13 December 2026, pass 2 on 13 December 2026) and
changed none; single reviewer, no agreement figure. `review-log.csv` holds the record
(96 rows); `data/examples/review-log.example.csv` shows the format only.

| File | Chapter |
|---|---|
| `taskcard.py`, `data/v0/task-card*.md`, `ch01.py` | Ch 1: task card checks, stub control |
| `ledger.py`, `docs/history-vol4-ledger.csv`, `ch02.py` | Ch 2: run records, HISTORY vs THIS RUN, matched-comparison check |
| `dataset.py`, `data/v0/LABEL_GUIDE.md`, `ch03.py` | Ch 3: schema, hash, author review log, data card |
| `splits.py`, `scorecard.py`, `decision.py`, `ch04.py` | Ch 4: dedup, grouped stratified split, seal, Wilson intervals, ship rule |
| `toytrain.py`, `ch05.py` | Ch 5: training loop in pure Python, two broken runs |
| `mlxdata.py`, `ch06.py`, `mac/` | Ch 6: mlx-lm chat JSONL export; LoRA run (Mac; one recorded run) |
| `debug.py`, `ch07.py` | Ch 7: DATA / FORMAT / TRAINING checks on three seeded faults |
| `teacher.py`, `stubs.py`, `ch08.py` | Ch 8: review sample, flagged slice, student on raw vs reviewed labels |
| `pairs.py`, `data/pairs/`, `ch09.py` | Ch 9: preference pairs, held-out split, abstain check |
| `quant.py`, `ch10.py` | Ch 10: toy weights at 32/8/4/2 bits, same split |
| `sealed.py`, `ch11.py` | Ch 11: open-once log, control vs candidate on sealed |
| `manifest.py`, `ch12.py` | Ch 12: release manifest, serving check, fallback |
| `licence.py`, `ch13.py` | Ch 13: Llama 3.2 release-folder checks, cost worksheet |
| `decision.py`, `ch14.py` | Ch 14: decision record |
| `solutions/`, `run_solutions.py` | One worked solution per chapter exercise (`chNN_solution.py`); each ends `chNN solution: OK` |
| `tests/` | stub tests on data and records |
| `runs/` | saved chapter outputs (`chNN.out`) |

Built with Llama: any adapter or fused model trained from Llama 3.2 must ship the
Llama 3.2 Community License, a `Notice` file and a name starting with "Llama".
