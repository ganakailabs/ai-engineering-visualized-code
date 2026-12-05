# vol5/mac: the Apple Silicon path (one recorded run)

Status, 21 November 2026 (late evening IST): scripts 00–05 were run on the author's
Apple M4 Max (36 GiB, macOS 26.2, mlx 0.32.4 / mlx-lm 0.32.2). Official
`meta-llama/Llama-3.2-1B-Instruct` was gated (401, no HF login). The run used
`mlx-community/Llama-3.2-1B-Instruct-bf16` @ `863c846a9ac6fad4e49e1743d52984dff262e953`.
Records are in `run-records/`. Scores are provisional until the v0 labels are reviewed.
The sealed test was not opened.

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

Disk first. The mlx-community bf16 copy of the 3B model is about 6.0 GiB (6,434,709,914
bytes listed on Hugging Face, checked 5 December 2026 IST), and `01_install_convert.sh`
stops unless about 8 GiB is free with the 5 GiB floor kept. The 1B run ended with 5.2 GiB
free, so free space first (for example by moving the 1B fused model and GGUF, about
4.6 GiB, off the disk) and keep every record in `run-records/`.

From `~/aiev-vol5/mac`:

```bash
df -h /                                   # need about 8 GiB free before starting
SIZE=3b bash 01_install_convert.sh         # official 3B convert, or the mlx-community bf16 fallback
SIZE=3b bash 02_control.sh                 # untuned 3B on dev and the regression box
SIZE=3b bash 03_train.sh                   # same flags as the 1B run, 3B base
SIZE=3b bash 04_eval_adapter.sh            # 3B adapter on the same dev and regression rows
source .venv-vol5/bin/activate
python out_of_task_mlx.py --model models/Llama-3.2-3B-Instruct-mlx \
  --out run-records/out-of-task-base-3b.json
python out_of_task_mlx.py --model models/Llama-3.2-3B-Instruct-mlx \
  --adapter adapters/Llama-Northwind-Triage-lora-3b-v0 \
  --out run-records/out-of-task-adapter-3b.json
df -h / | tee -a run-records/disk.log
```

If `03_train.sh` runs out of memory, follow the fallbacks it prints, one at a time, and keep
every log (for example `SIZE=3b RUN=layers8 NUM_LAYERS=8 bash 03_train.sh`, then the same
`SIZE` and `RUN` for `04_eval_adapter.sh`). `05_fuse_try.sh` is for the 1B run only. Do
not open the sealed test. Training time and peak memory for 3B are in `train-3b-v0.log` and `train-3b-v0.meta`.
