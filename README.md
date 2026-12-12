# AI Engineering Visualized: companion code

Companion code for the **AI Engineering Visualized** series by Prateek Singh / Ganak AI Labs.
Every volume builds the same Northwind Goods support assistant, one folder per volume.
Python 3.10+. Vol 1 uses the standard library only; Vol 2 Chapters 12-13 (and the Vol 2 suite)
also need the official MCP Python SDK, pinned in `requirements.txt` (`mcp==2.3.0`). A scripted
stub model is the default, so no API key, network or cost is needed. Run every command from the repo root (this folder).

| Folder | Book | Run |
|---|---|---|
| [`vol1/`](vol1/) | Vol 1: A Visual Guide to Building LLM Apps, RAG and Agents (Ch 1-24) | `python3 vol1/run_all.py` |
| [`vol2/`](vol2/) | Vol 2: Agents in production (Ch 1-17) | `pip install -r requirements.txt`, then `python3 vol2/run_solutions.py` |
| [`vol3/`](vol3/) | Vol 3: RAG & Knowledge Systems (Ch 1-16 and capstone) | `python3 vol3/run_solutions.py` |
| [`vol4/`](vol4/) | Vol 4: Production AI (Ch 1-16, capstone, joined drill) | `python3 vol4/run_solutions.py` |
| [`vol5/`](vol5/) | Vol 5: Fine-Tuning & Small Models (Ch 1-14) | `python3 vol5/run_solutions.py` |
| [`vol6/`](vol6/) | Vol 6: AI Security (Ch 1-14) | `python3 vol6/solutions/run_solutions.py` |

Get the book: https://leanpub.com/ai-engineering-visualized

## vol1/

Chapters `vol1/ch01.py` ... `vol1/ch24.py`, exercise solutions in `vol1/solutions/`, tests in
`vol1/tests/`. See [`vol1/README.md`](vol1/README.md) for the stub model and the optional
Ollama setup (`AIEV_MODEL=ollama:llama3.2`).

    python3 vol1/run_all.py         # every chapter, then every exercise solution
    python3 vol1/ch05.py            # one chapter

## vol2/

Chapters `vol2/ch01.py` ... `vol2/ch17.py`, solutions in `vol2/solutions/`, tests in
`vol2/tests/`, real-model run logs in `vol2/runs/`. Vol 2 reuses the Vol 1 modules from
`vol1/` (via `vol2/_root.py`), so keep both folders together. See
[`vol2/README.md`](vol2/README.md).

    python3 vol2/run_solutions.py   # every Vol 2 exercise solution and test
    python3 vol2/ch01.py            # one chapter

## vol3/

Chapters `vol3/ch01.py` ... `vol3/ch16.py` and `vol3/capstone.py`, fixture sources in
`vol3/knowledge/`, solutions in `vol3/solutions/`, tests in `vol3/tests/`, real-model run
logs in `vol3/runs/`. Vol 3 reuses `vol2/` and `vol1/` (via `vol3/_root.py`).
See [`vol3/README.md`](vol3/README.md).

    python3 vol3/run_solutions.py   # every Vol 3 exercise solution and test

## vol4/

Chapters `vol4/ch01.py` ... `vol4/ch16.py`, `vol4/capstone_alternatives.py` and
`vol4/drill.py`, solutions in `vol4/solutions/`, tests in `vol4/tests/`, saved outputs in
`vol4/runs/` and a local-model evidence pack in `vol4/runs/evidence/`. Vol 4 reuses
`vol3/`, `vol2/` and `vol1/` (via `vol4/_root.py`), so keep the folders together. The
book edition prints tag `vol4-ed1`. See [`vol4/README.md`](vol4/README.md).

    git checkout vol4-ed1           # the code the Vol 4 book prints
    python3 vol4/run_solutions.py   # every Vol 4 exercise solution and test

Network is needed only for `git clone` and `pip install -r requirements.txt`; the Vol 4
labs, solutions and tests then run with no network (Chapter 1's server binds
`127.0.0.1` only). `vol4-ed1` was tested on Linux and macOS (Apple Silicon). Windows in PowerShell
(`.venv\Scripts\Activate.ps1`, `python` for `python3`) should work but is untested.

## vol5/

Chapters `vol5/ch01.py` ... `vol5/ch14.py`, solutions in `vol5/solutions/`, tests in
`vol5/tests/`, saved outputs in `vol5/runs/`. Vol 5 is self-contained (Python standard
library only, no network, no model download) and does not need `vol1/` to `vol4/`. The
Apple Silicon path in `vol5/mac/` needs `mlx-lm` and one recorded run is in
`vol5/mac/run-records/`. Not tagged yet. See [`vol5/README.md`](vol5/README.md).

    python3 vol5/run_all.py         # every chapter, the tests and the solutions
    python3 vol5/run_solutions.py   # every Vol 5 exercise solution

## vol6/

Chapters `vol6/ch01.py` ... `vol6/ch14.py`, solutions in `vol6/solutions/`, tests in
`vol6/tests/`, saved outputs in `vol6/runs/`. Vol 6 is self-contained (Python standard
library only, no network, no live model) and does not need `vol1/` to `vol5/`. Every fixture
is fictional and every printed number is simulated. Not tagged yet. See
[`vol6/README.md`](vol6/README.md).

    python3 vol6/run_all.py                    # every chapter lab, then the tests
    python3 vol6/solutions/run_solutions.py    # every Vol 6 exercise solution

## Reporting a problem

Errata and code problems: https://github.com/ganakailabs/ai-engineering-visualized-code/issues
(include the volume, chapter, command, Python version and the output you got).

## License

Code: MIT (see LICENSE). The book text and illustrations are not covered by this license.
