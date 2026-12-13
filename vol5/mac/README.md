# vol5/mac: the Apple Silicon path (one recorded run)

Status, 21 November 2026 (late evening IST): scripts 00–05 were run on the author's
Apple M4 Max (36 GiB, macOS 26.2, mlx 0.32.4 / mlx-lm 0.32.2). Official
`meta-llama/Llama-3.2-1B-Instruct` was gated (401, no HF login). The run used
`mlx-community/Llama-3.2-1B-Instruct-bf16` @ `863c846a9ac6fad4e49e1743d52984dff262e953`.
Records are in `run-records/`. These dev and regression scores were measured on the v0
labels; the author review of 13 December 2026 changed no label. The sealed test was opened
once, clean, on 13 December 2026 (aggregate numbers only, see
`run-records/MEASURED-FACTS-SEALED.txt`); any further score on it is contaminated.

Order:

1. `00_record_mac.sh`: write chip, memory, macOS, Python into `run-records/mac.txt`.
2. Accept the Llama 3.2 Community License on Hugging Face for
   `meta-llama/Llama-3.2-1B-Instruct`, then log in with the Hugging Face CLI. Never
   paste a token into a file, a commit or a chat.
3. `01_install_convert.sh`: virtualenv, `mlx-lm[train]`, convert the official 1B weights.
4. `python3 ../ch06.py` (on any machine) to write `runs/mlx-data-v0/`; copy it here as `data/v0`.
5. `02_control.sh`: score the untuned base on dev with `score_mlx.py`.
6. `03_train.sh`: one LoRA run; if memory runs out, follow the fallbacks it prints.
7. `04_eval_adapter.sh`: score the adapter on the same dev set, same template.
8. `05_fuse_try.sh`: fuse, try GGUF export, record what happened.

Keep `LICENSE`, `Notice` and a README showing "Built with Llama" beside any adapter.

## The 3B comparison (run 5 December 2026 IST)

The same recipe on Llama 3.2 3B Instruct, so the book can compare a 3B adapter with the
recorded 1B one on the same data, template and decoding. Every script that takes part
reads `SIZE` (from `size.sh`); with `SIZE` unset it behaves exactly as on 21 November 2026,
so the 1B records are never overwritten. 3B records get `3b` in their names
(`model-source-3b.txt`, `control-3b-*`, `train-3b-v0.*`, `candidate-3b-*`).

Status: the comparison was run on 5 December 2026 IST with `run_3b_chain.sh`
(01, 02, 03, 04 and the out-of-task check, `SIZE=3b FLOOR_GB=2`). The records are the
`*-3b-*` files in `run-records/`, summarised in `run-records/MEASURED-FACTS-3B.txt`.
`FLOOR_GB` (default 5) sets the free-space floor the disk checks use; the 3B run used 2.
The 3B fused model and GGUF were not made (7.2 GiB free after the run).

Disk and the floor. The mlx-community bf16 copy of the 3B model is 6,434,712,469 bytes
(5.993 GiB, measured on the Mac). `01_install_convert.sh` and `03_train.sh` stop when free space (whole GiB) is below
`FLOOR_GB`. Before the 3B download, `01` also stops when free space minus 8 GiB would be
below `FLOOR_GB`. The default floor is 5 GiB. The 3B run of 5 December 2026 IST started
with 13 GiB free and was run with `FLOOR_GB=2` to leave a margin on a tight disk (it
ended with 7.2 GiB free). `FLOOR_GB=2 SIZE=3b bash run_3b_chain.sh` runs the whole chain below and logs each
disk check to `run-records/run-3b-driver.log`. Never lower the floor below what you can
afford to lose, and keep every record in `run-records/`. 3B records use
`disk-3b.log` and `mac-3b.txt`, so the 1B `disk.log` and `mac.txt` are never appended to.

The commands below are the same steps by hand.

From `~/aiev-vol5/mac`:

```bash
df -h /                                   # with the default FLOOR_GB=5, about 8 GiB of room
FLOOR_GB=2 SIZE=3b bash 01_install_convert.sh         # official 3B convert, or the mlx-community bf16 fallback
SIZE=3b bash 02_control.sh                 # untuned 3B on dev and the regression box
FLOOR_GB=2 SIZE=3b bash 03_train.sh                   # same flags as the 1B run, 3B base
SIZE=3b bash 04_eval_adapter.sh            # 3B adapter on the same dev and regression rows
source .venv-vol5/bin/activate
python out_of_task_mlx.py --model models/Llama-3.2-3B-Instruct-mlx \
  --out run-records/out-of-task-base-3b.json
python out_of_task_mlx.py --model models/Llama-3.2-3B-Instruct-mlx \
  --adapter adapters/Llama-Northwind-Triage-lora-3b-v0 \
  --out run-records/out-of-task-adapter-3b.json
df -h / | tee -a run-records/disk-3b.log
```

If `03_train.sh` runs out of memory, follow the fallbacks it prints, one at a time, and keep
every log (for example `SIZE=3b RUN=layers8 NUM_LAYERS=8 bash 03_train.sh`, then the same
`SIZE` and `RUN` for `04_eval_adapter.sh`). `05_fuse_try.sh` is for the 1B run only. Do
not open the sealed test again (it was opened once, on 13 December 2026). Training time and peak memory for 3B are in `train-3b-v0.log` and `train-3b-v0.meta`.

## Quantisation and Ollama (run 5 December 2026 IST)

- `FLOOR_GB=3 bash 06_quantise.sh`: 8-bit and 4-bit copies of the fused 1B model with
  `mlx_lm.convert -q --q-bits 8|4 --q-group-size 64 --q-mode affine`, each scored on dev and
  regression with `score_mlx.py`; labels compared with the fused 16-bit run. Records:
  `run-records/quant-*`.
- `FLOOR_GB=3 bash 07_ollama_compare.sh`: `ollama create` from the fused GGUF, then
  `ollama_score.py` (same prompt string, raw, temperature 0, 8 tokens). On Ollama 0.40.19
  the import worked but the model failed to load (`ollama-1b.log`,
  `ollama-1b-gguf-error.txt`), so no Ollama labels exist.
- `07b_ollama_safetensors.sh`: the same comparison from the safetensors folder. Not run:
  it stopped at its disk check (4.2 GiB free).
- Summary: `run-records/MEASURED-FACTS-QUANT.txt`. Nothing here opens the sealed test.

