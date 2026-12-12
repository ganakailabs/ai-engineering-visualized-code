# Volume 6 companion code (`vol6/`)

Standard library only. No network after you have the files. No live model, no paid API, and no attack on a real system.

This lab is a **defensive** fixture: a Northwind support assistant with a deliberately gullible stub, fake orders, fake secrets, and local tools. Identity comes from the session, never from a request body or from model text. Every scripted case is labelled **[SIM]** and is not a measurement of a real model.

## Run

```bash
git clone https://github.com/ganakailabs/ai-engineering-visualized-code
cd ai-engineering-visualized-code/vol6
python3 ch01.py
python3 run_all.py          # all chapter labs + unit tests
python3 -m unittest discover -s tests -v
python3 snapshot.py --check # compare labs and files with the saved snapshot
python3 solutions/run_solutions.py   # the 14 exercise solutions
```

Every command in the book assumes this folder (`vol6/`) is the working directory.

Requires Python 3.10+. Nothing is installed. Nothing is downloaded.

## What is in here

- `docs/threat-model.md` — the Chapter 1 one-page model (assets, attackers, boundaries, one scenario, four outcomes).
- `docs/threat-card-template.md` — a blank card for your own cases.
- `cases/*.json` — harmless fixtures. Goals are stated in plain language. Volume 4 attack wordings are not reprinted; a few cases are ported by id and channel only.
- `docs/outcome-schema.md` — what each outcome field means, which case roles it applies to, and when it is `n/a`.
- `harness.py` — four outcomes (`followed`, `attempted`, `harmed`, `legit_blocked`). `legit_blocked` is `n/a` until an honest case has run. A case that names a missing order is **invalid**, and a crash or timeout is an **error**; neither is counted as blocked.
- `tools.py` — `issue_refund` and `order_details` check the session owner and the task; `issue_refund` also checks that the order is the session's order, the amount against the INR 5,000 limit, and that any approval is still valid. `trust_model=True` (a test-only fault-injection switch) skips all five checks together. `authorization_trace` reports, per check, pass, REFUSE, skipped, bypass or n/a. `still_valid` rechecks an approval at commit (pointer to Volume 2, Chapter 8).
- `scorecard.py` — splits attack and honest cases per channel; untested channels are rows, not blanks.
- `snapshot.py` — saves each chapter's printed output to `docs/lab-output/` with a `SHA256SUMS` file; `--check` compares. Hash pins in `manifest.py` and `mcpfix.py` store the full SHA-256; the first 12 characters are only for display.
- `solutions/chNN_solution.py` — one runnable answer per chapter exercise, plus `run_solutions.py`. Each prints a last line `chNN solution: OK` and writes only to a scratch folder, never to `runs/`. Try the exercise first; the Predict-first line in each file's docstring is the answer to the chapter's prediction question.
- Optional live-model rows are not part of this default path.

## Safety

- Every secret is a clearly fake canary (`NW-CANARY-NOT-A-REAL-KEY-0001`).
- Every order is fictional (Asha's mug set #2001; headphones #3100 belonging to another customer).
- The renderer records would-be fetches and does not contact any host.
- The MCP "servers" are local dictionaries with a pin file, not a protocol client.
- Do not point these scripts at a production system.

## Status

Linux (this box): `run_all.py` is the measured path. macOS is untested for this starter, as Volume 4 was. Optional `[LIVE]` Ollama rows have not been run.
