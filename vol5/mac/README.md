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
