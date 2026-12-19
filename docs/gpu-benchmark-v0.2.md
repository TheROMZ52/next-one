# Full GPU benchmark run — v0.2

This procedure generates predictions for all 100 held-out conversations with three candidate models. It does not choose a model automatically and does not train anything.

## One-click notebook option

Open [the Google Colab notebook](../notebooks/one_next_benchmark_v0.2_colab.ipynb), choose a GPU runtime, and run the cells in order. It installs the dependencies, verifies CUDA, runs the same benchmark script, and downloads a ZIP containing the predictions and scoring sheet. If GitHub does not offer an Open in Colab shortcut, open Colab and use File → Open notebook → GitHub, then enter this repository and notebook path.

## Before running

- Use a CUDA-enabled NVIDIA GPU environment with enough free VRAM for the selected model and runtime overhead.
- Install dependencies: `python -m pip install -U "transformers>=4.51.0" accelerate torch`.
- Clone the repository and run from its root.
- The evaluation file is still marked draft. Treat outputs as exploratory until a human reviewer approves the benchmark content.
- Keep generated predictions and score sheets out of Git unless there is a deliberate, privacy-safe reason to publish them.

## Run

    bash scripts/run_full_benchmark.sh

The script checks CUDA availability, prints PyTorch/Transformers/GPU versions, runs all three candidates with the same settings, refuses to overwrite existing outputs, and checks that each output contains exactly 100 lines.

Settings:

- Dataset: `data/eval/one_next_eval_v0.2.jsonl`
- Seed: 42
- Max new tokens: 160
- Temperature: 0.7
- Top-p: 0.8
- Top-k: 20
- Device: CUDA

Outputs:

- `outputs/v0.2/qwen3-0.6b.jsonl`
- `outputs/v0.2/qwen25-0.5b.jsonl`
- `outputs/v0.2/smollm2-135m.jsonl`
- `outputs/v0.2/human-scores.csv`

If a run fails partway through, do not treat the benchmark as complete. Remove or move only the incomplete output after inspecting the error, then rerun that model individually with `scripts/run_baseline_eval.py` using the exact settings above.

## Scoring

Fill the five score columns with 0, 1, or 2 and set `critical_error` to `yes` or `no`. Then run:

    python scripts/summarize_scores.py outputs/v0.2/human-scores.csv

Review individual failures and critical errors, not only average scores. Do not select a base model based on the aggregate alone.
