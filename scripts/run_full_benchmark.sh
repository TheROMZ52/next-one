#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

INPUT="data/eval/one_next_eval_v0.2.jsonl"
OUTPUT_DIR="outputs/v0.2"
SEED=42
MAX_NEW_TOKENS=160
TEMPERATURE=0.7
TOP_P=0.8
TOP_K=20

if [[ ! -f "$INPUT" ]]; then
  echo "Missing evaluation file: $INPUT" >&2
  exit 1
fi

python - <<'PY'
import torch
import transformers
if not torch.cuda.is_available():
    raise SystemExit("CUDA GPU not detected. Run this benchmark on a CUDA-enabled GPU machine.")
print("PyTorch:", torch.__version__)
print("Transformers:", transformers.__version__)
print("GPU:", torch.cuda.get_device_name(0))
print("CUDA:", torch.version.cuda)
PY

mkdir -p "$OUTPUT_DIR"

run_model() {
  local model="$1"
  local output="$2"
  if [[ -e "$output" ]]; then
    echo "Refusing to overwrite existing output: $output" >&2
    exit 1
  fi
  python scripts/run_baseline_eval.py \
    --model "$model" \
    --input "$INPUT" \
    --output "$output" \
    --device cuda \
    --max-new-tokens "$MAX_NEW_TOKENS" \
    --temperature "$TEMPERATURE" \
    --top-p "$TOP_P" \
    --top-k "$TOP_K" \
    --seed "$SEED"
  local count
  count="$(wc -l < "$output" | tr -d ' ')"
  if [[ "$count" != "100" ]]; then
    echo "Expected 100 predictions for $model, got $count" >&2
    exit 1
  fi
}

run_model "Qwen/Qwen3-0.6B" "$OUTPUT_DIR/qwen3-0.6b.jsonl"
run_model "Qwen/Qwen2.5-0.5B-Instruct" "$OUTPUT_DIR/qwen25-0.5b.jsonl"
run_model "HuggingFaceTB/SmolLM2-135M-Instruct" "$OUTPUT_DIR/smollm2-135m.jsonl"

python scripts/create_score_sheet.py \
  "$OUTPUT_DIR/qwen3-0.6b.jsonl" \
  "$OUTPUT_DIR/qwen25-0.5b.jsonl" \
  "$OUTPUT_DIR/smollm2-135m.jsonl" \
  --output "$OUTPUT_DIR/human-scores.csv"

printf '\nBenchmark generation complete. Review all predictions before scoring.\n'
printf 'Predictions: %s\n' "$OUTPUT_DIR"
printf 'Score sheet: %s/human-scores.csv\n' "$OUTPUT_DIR"
