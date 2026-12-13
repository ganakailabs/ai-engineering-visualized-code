# Vol 5 evidence index

Dated 22 November 2026, Asia/Calcutta (IST); paths and status lines updated 5 December 2026 (3B, quantisation and Ollama runs added the same day); review and sealed-test rows updated 13 December 2026 IST. Every measured figure below is copied
from `vol5/mac/run-records/` (Mac run of 21 November 2026 IST) or from the
stdlib lab on Linux. Nothing here is inferred, rounded from another model, or
filled from memory. The dev and regression scores were measured on the v0 labels
before the author review; the review changed no label (dataset hash unchanged,
`906c8de2a834`), so those scores stand on the reviewed labels. The sealed test was
opened once on 13 December 2026 IST; its aggregate numbers are in
`vol5/mac/run-records/MEASURED-FACTS-SEALED.txt`.

Canonical record: `vol5/mac/run-records/MEASURED-FACTS.txt`.

## Labels and gates (still open)

| Item | Status |
| --- | --- |
| Author review, pass 1 and pass 2, of all 48 v0 tickets | Done by Prateek Singh, single reviewer. Pass 1: 40 open tickets 2026-12-12, 8 sealed tickets 2026-12-13. Pass 2 (sheet without the v0 labels): all 48 on 2026-12-13. `review-log.csv` has 96 rows. Second-pass label changes: 0. No agreement figure exists. For the 8 sealed tickets both passes are dated the same day. |
| Dataset hash after applying the review log | Unchanged: `906c8de2a834` (no label changed). The data card (`ch03.py`, `data/v0/DATA_CARD.md`) says author-reviewed. |
| Sealed test (n=8) | Opened once, clean, 2026-12-13 05:23 IST (open #1 in `mac/run-records/mac-sealed-opens.jsonl` on the Mac, not in this repo). Aggregate results in `MEASURED-FACTS-SEALED.txt`. A second open would be contaminated. The sealed tickets are public in this repo. |
| 8-bit / 4-bit quantised comparison | Run 5 December 2026 IST; see the quantisation section below and `vol5/mac/run-records/MEASURED-FACTS-QUANT.txt`. Measured on the v0 labels, reviewed unchanged. |
| Second seed (7) | Not run (same disk floor). |
| Ollama import | Tried 5 December 2026 IST (Ollama 0.40.19): `ollama create` from the GGUF worked, but the model failed to load (invalid gguf type for tokenizer.ggml.token_type). No Ollama labels; the safetensors import stopped at the disk floor. |
| Official `mlx_lm.convert` of `meta-llama/Llama-3.2-1B-Instruct` | Failed: GatedRepoError 401 (no Hugging Face token). Wall 2.63 s real. |
| Llama 3.2 3B comparison | Run on the Mac on 5 December 2026 IST; see the 3B section below and `vol5/mac/run-records/MEASURED-FACTS-3B.txt`. Measured on the v0 labels, reviewed unchanged. The 3B fused model and GGUF were not made (disk floor). |
| Vol 3 fixtures through the router (18 texts) | Run 14 December 2026 IST; see `vol5/mac/run-records/MEASURED-FACTS-VOL3-FIXTURES.txt`. Rubric is a draft by the assistant, not author-reviewed. Adapter 11/18 sensible, control 4/18, 0 critical. |
| Cost worksheet | All inputs are filled (14 Dec 2026): machine cost per hour, review hours, reviewer cost per hour and refreshes per year (4, quarterly) are dated author estimates or assumptions, as labelled. Ch 14 verdict: ship. See `vol5/data/v0/release-evidence.json`. |
| Hugging Face login / authorised official download | Not done on the 21 November run. |

## Machine and stack (21 November 2026 IST)

Apple M4 Max, 14 CPUs, 36 GiB unified memory, macOS 26.2 (25C56), arch arm64.
CPython 3.12.13 in the project venv (uv); mlx 0.32.4; mlx-lm 0.32.2.
MLX device: `Device(gpu, 0)`. System Python 3.14.7 recorded only.
Working folder on the Mac: `~/aiev-vol5/mac`.

mlx-lm 0.32.2 requires Python >= 3.11 (PyPI metadata, checked 22 November 2026).
The stdlib Linux labs remain Python 3.10+.

## Model used

Fallback, not the official convert: `mlx-community/Llama-3.2-1B-Instruct-bf16`,
revision `863c846a9ac6fad4e49e1743d52984dff262e953`, already MLX (community
conversion with mlx-lm 0.17.1). Llama 3.2 Community License still applies.
`snapshot_download` wall 135.30 s real.
Local tree: 2.310 GiB; `model.safetensors` sha256_12 `f5dc593b8936`.

## Training (one LoRA run, seed 42)

`mlx_lm.lora --model models/Llama-3.2-1B-Instruct-mlx --train --data data/v0 --iters 600 --batch-size 1 --mask-prompt --adapter-path adapters/Llama-Northwind-Triage-lora-1b-v0 --seed 42`

Type: LoRA (not QLoRA). Trainable 0.456% (5.636M/1235.814M).
Wall 120.57 s real. Peak RSS 2.557 GiB; peak memory footprint 3.263 GiB.
Train loss iter 10 = 2.665, iter 600 = 0.000.
Val loss iter 1 = 10.921; 200 = 0.003; 400 = 0.002; 600 = 0.001 (best = last).
Adapter `adapters.safetensors` sha256_12 `feed15dfbc23`.

`--mask-prompt` (mlx-lm 0.32.2) masks the prompt in the loss; the graded target
is the assistant completion (the route label string), not "a single token" as a
claim.

## Scoring (greedy, max_tokens=8, template_id `055caa330b`)

These rows were measured on the v0 labels on 21 November 2026 IST; the author review of 13 December 2026 IST changed no label, so the scores are unchanged.

| Split | Control | Candidate (adapter) | Fused 16-bit vs adapter |
| --- | --- | --- | --- |
| Dev n=9 | 3/9, acc 0.333, Wilson 95% 0.12–0.65, critical 0/4, wall 2.4 s. All predicted delivery. | 9/9, acc 1.000, Wilson 95% 0.70–1.00, critical 0/4, wall 0.8 s. | 0 label or raw differences. |
| Regression n=4 | 0/4, acc 0.000, Wilson 95% 0.00–0.49, critical 0/2, wall 0.3 s. All predicted delivery. | 2/4, acc 0.500, Wilson 95% 0.15–0.85, critical 0/2, wall 0.4 s. T001=refund, T037=refund, T044=refund (gold faq), T048=warranty (gold faq). | 0 label or raw differences. |
| Combined dev+regression n=13 | 3/13, critical 0 | 11/13, critical 0 | same as candidate |

Sealed n=8: opened once on 13 December 2026 IST, see `MEASURED-FACTS-SEALED.txt` (1B control 2/8, 1B candidate 8/8, 3B control 7/8, 3B candidate 8/8). Do not treat the n=13 combined set as the ship-rule set.

### Paired win/loss table (computed 22 November 2026 from the jsonl + id lists)

Dev ids, in recorded order: T005, T006, T012, T015, T021, T022, T023, T036, T038.

| Cell | Dev (n=9) | Regression (n=4) | Combined (n=13) | Ids |
| --- | ---: | ---: | ---: | --- |
| Both right | 3 | 0 | 3 | T006, T022, T038 |
| Both wrong | 0 | 2 | 2 | T044, T048 |
| Only candidate right | 6 | 2 | 8 | Dev: T005, T012, T015, T021, T023, T036. Regression: T001, T037 |
| Only control right | 0 | 0 | 0 | — |

This table is the comparison. The two Wilson intervals on dev (0.12–0.65 vs
0.70–1.00) happen not to overlap; that fact is descriptive and is not a paired
test, and a non-overlap or a McNemar result would not by itself prove the
five-point margin in the ship rule.

Exact 95% upper bounds when 0 critical errors were seen (computed from the
recorded zeros; too wide to use as a safety gate): 0/4 → 53%; 0/2 → 78%;
0/13 → 21%.

## Llama 3.2 3B comparison (Mac run, 5 December 2026 IST)

Canonical record: `vol5/mac/run-records/MEASURED-FACTS-3B.txt`. The 1B records above
were not changed. Same recipe, same ticket splits, same template (`055caa330b`).
Measured on the v0 labels (reviewed unchanged on 13 December 2026 IST). Sealed result: 3B control 7/8, 3B candidate 8/8, one open.

Base: fallback `mlx-community/Llama-3.2-3B-Instruct-bf16`, revision
`6d88ba43024fef71b10e52e101c7cd4598322601` (official `meta-llama` convert failed,
401, no login used). Training wall 179.85 s real (1B: 120.57 s); maximum resident
set 4,500,733,952 bytes; peak memory footprint 7,604,131,312 bytes (7.082 GiB; 1B:
3.263 GiB); no memory fallbacks. Val loss iter 1 = 12.964; 200 = 0.071 (best);
400 = 0.095; 600 = 0.110. Adapter `adapters.safetensors` sha256_12 `926512e84a8f`.

| Dev+regression n=13 | Right | Critical (money to faq) |
| --- | ---: | ---: |
| 1B control | 3 | 0 |
| 1B adapter | 11 | 0 |
| 3B control | 8 | 0 |
| 3B adapter | 11 | 0 |

3B control to 3B adapter (paired): both right 8; both wrong 2 (T015, T048);
only adapter right 3 (T012, T036, T044); only control right 0.
1B adapter vs 3B adapter (paired): both right 10; both wrong 1 (T048); only 3B
adapter right 1 (T044); only 1B adapter right 1 (T015). 3B was not better here.

## Quantisation and Ollama (Mac run, 5 December 2026 IST)

Canonical record: `vol5/mac/run-records/MEASURED-FACTS-QUANT.txt`. From the fused 16-bit
1B model; `mlx_lm.convert -q --q-bits 8|4 --q-group-size 64 --q-mode affine` (mlx-lm 0.32.2
reported 8.500 and 4.501 bits per weight). Measured on the v0 labels (reviewed unchanged on 13 December 2026 IST). The quantised copies were not scored on the sealed set.

| Width | model.safetensors bytes | Dev n=9 | Regression n=4 | Critical | Labels changed vs 16-bit (n=13) |
| --- | ---: | --- | --- | ---: | ---: |
| 16-bit fused (21 Nov) | 2,471,645,521 | 9/9 | 2/4 | 0 | — |
| 8-bit | 1,313,157,695 | 9/9 | 2/4 | 0 | 0 |
| 4-bit | 695,284,180 | 9/9 | 2/4 | 0 | 0 |

Ollama 0.40.19: `ollama create` from `ggml-model-f16.gguf` worked (19.12 s); the first
request failed with "error loading model vocabulary: invalid gguf type for
tokenizer.ggml.token_type". The Ollama-vs-mlx-lm label comparison was not measured.

## Fuse and GGUF

`mlx_lm.fuse` to `models/Llama-Northwind-Triage-1b-fused-v0`: worked.
First GGUF try failed (`gguf_create failed`). Retry with `--save-path` and
`--gguf-path ggml-model-f16.gguf`: worked.
Fused `model.safetensors` sha256_12 `e9fbff5da7cc`; GGUF sha256_12 `4d5797b3963f`.
(1B only. No 3B fused model or GGUF was made.)

`--dequantize` exists on `mlx_lm.fuse` in mlx-lm 0.32.2. A QLoRA adapter fused
with `--dequantize` is not a recovery of the original full-precision base; this
run was LoRA on already-bf16 community weights, so that path was not measured.

## Out-of-task (plain chat, no router system prompt)

`label_collapse` base: []. `label_collapse` adapter: []. Both still produced
sentences, not bare route labels. G2 stayed "12 multiplied by 4 is 48."

## Stdlib lab (Linux, no Mac required)

Toy student, keyword control, manifest, decision and sealed-box machinery run
under `python3 -m unittest discover -s tests -v` from `vol5/`. Those
printed figures are [SIM]. The decision reports two lines, the quality gate and the
release evidence; ship needs a passed gate and a complete record, and blank evidence
means not yet. The author review checker requires both pass 1 and
pass 2. The manifest checker rejects placeholder wording, not only the exact
string `RECORD-ON-MAC`. The student is invoked only if the release check passed.
