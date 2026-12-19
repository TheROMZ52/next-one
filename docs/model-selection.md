# Base model selection

## Candidate summary

| Model | Parameters | Intended role | Current assessment |
|---|---:|---|---|
| `HuggingFaceTB/SmolLM2-135M-Instruct` | 135M | Lowest-footprint baseline | Official model card says it primarily understands and generates English. Keep it as a size baseline, not the assumed Persian winner. |
| `Qwen/Qwen3-0.6B` | 0.6B | Main multilingual candidate | Official model card reports 100+ languages and dialects, multi-turn dialogue and instruction following. Persian is not named explicitly in the card, so this still needs Persian evaluation. |
| `Qwen/Qwen2.5-0.5B-Instruct` | 0.49B | Optional comparison | Official model card reports more than 29 languages and instruction tuning, but does not name Persian explicitly. |

All three model cards show Apache-2.0 licensing at the time of review. Recheck the license and model-card terms before redistribution.

## Current decision

No base model has been selected yet. A four-prompt CPU smoke test is documented in [docs/persian-baseline-pilot.md](persian-baseline-pilot.md). Qwen3-0.6B was the least weak of the three in that tiny sample, but it still made a serious factual error and is not approved. SmolLM2-135M produced incoherent Persian in the pilot; Qwen2.5-0.5B-Instruct also produced off-topic and factually incorrect answers.

- SmolLM2-135M is useful as a very small baseline, but its documented English focus makes it a weak default for a Persian-first product.
- Qwen3-0.6B is the leading candidate to benchmark because its model card describes multilingual post-training and multi-turn dialogue. Its parameter count is about 4.4 times the 135M candidate, so it is a deliberate quality-versus-footprint trade-off.
- The model card's claim of 100+ languages does not prove strong Persian performance. Compare actual outputs on the held-out Persian evaluation set before deciding.

## Reproducible baseline evaluation

Install the evaluation dependencies:

```bash
python -m pip install -U "transformers>=4.51.0" accelerate torch
```

Run the Qwen3 candidate:

```bash
python scripts/run_baseline_eval.py \
  --model Qwen/Qwen3-0.6B \
  --input data/eval/one_next_eval_v0.2.jsonl \
  --output outputs/qwen3-0.6b-v0.2.jsonl \
  --device cuda
```

Run the small SmolLM2 baseline:

```bash
python scripts/run_baseline_eval.py \
  --model HuggingFaceTB/SmolLM2-135M-Instruct \
  --input data/eval/one_next_eval_v0.2.jsonl \
  --output outputs/smollm2-135m-v0.2.jsonl \
  --device cuda
```

The evaluation runner removes the final reference assistant message before inference, keeps the full preceding conversation as context, uses the same sampling settings, and writes predictions beside their references for manual scoring. It defaults to non-thinking mode for Qwen3. Results are not automatically graded.

For an 8 GB laptop, prefer a cloud GPU for the 0.6B run. CPU evaluation is supported but may be slow. The evaluation runner uses full-precision weights on CPU and does not quantize the model.

## Human scoring rubric

Score each generated answer from 0 to 2 on each dimension:

- Relevance: answers the actual question and follows the requested format.
- Persian: natural, readable Persian without unnecessary language mixing.
- Correctness: factually and technically sound; code is valid where applicable.
- Context: uses previous turns correctly and does not forget constraints.
- Calibration: acknowledges missing information rather than inventing details.

Maximum: 10 points per conversation. Report average scores by category and separately note severe factual or instruction-following failures. Do not select a model from a few impressive examples; review all evaluation items and expand the held-out set before a final choice.


## Full v0.2 GPU benchmark

Use the reproducible three-model runner in [docs/gpu-benchmark-v0.2.md](gpu-benchmark-v0.2.md):

```bash
bash scripts/run_full_benchmark.sh
```

It checks CUDA, records the runtime/GPU versions in the console, uses identical generation settings for all candidates, refuses to overwrite outputs, and prepares one human-scoring CSV. The v0.2 set remains a draft until human approval; generated scores are exploratory until then.
