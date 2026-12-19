# One Next | وان نکس

**Persian-first conversational language model**

One Next is an experimental Persian-first LLM project. The initial strategy is supervised fine-tuning (SFT) of a small open-weight base model, with LoRA/QLoRA adapters.

## Project goals

- Persian-first conversational ability
- Small model footprint
- Reproducible dataset preparation and training
- Transparent evaluation before publishing model weights

## Initial model direction

The smallest baseline is **HuggingFaceTB/SmolLM2-135M-Instruct**, but its official model card says it primarily understands and generates English. **Qwen/Qwen3-0.6B** is the leading multilingual candidate to benchmark, not a final selection: its card reports support for 100+ languages and dialects but does not name Persian explicitly. Compare real Persian outputs and memory use before choosing. See [docs/model-selection.md](docs/model-selection.md).

Fine-tuning does not create new general knowledge from a small Q&A file. It adapts an existing model's behavior and response style. The Latifi-ai-mini data, if suitable and permitted, will be treated only as a small seed dataset.

## Hardware plan

- **Local laptop (8 GB RAM):** inspect and clean datasets, run preprocessing and lightweight evaluation.
- **Cloud GPU:** perform the actual LoRA/QLoRA training.
- **Storage:** keep raw datasets and model checkpoints out of Git; use Git LFS or model hosting only for intentionally published artifacts.

## Repository layout

```text
configs/             project settings
data/raw/            original datasets and extracted source files
data/seed/           small manually authored starter conversations
data/curated/        draft training candidates (approval required)
data/eval/           held-out evaluation candidates; never train on these
data/processed/      reviewed and normalized JSONL (not committed by default)
scripts/             inspection, conversion, validation, and leakage checks
training/            training configuration and scripts (coming next)
docs/                project and dataset documentation
```

## Current status

- [x] Inspect Latifi-ai-mini source schema and audit data quality
- [x] Add safe archive extraction and flexible Q&A conversion utilities
- [x] Define the One Next conversation schema and initial behavior contract
- [x] Add a 21-example Persian starter corpus for schema and behavior testing
- [x] Add chat dataset validation and an approval gate
- [x] Add 53 training-candidate conversations, including multi-turn examples (draft; not approved)
- [x] Add 16 separate evaluation candidates, including multi-turn examples (draft; never include in training)
- [x] Add model candidate registry and reproducible baseline evaluation runner
- [x] Run a four-prompt CPU smoke test on three small base models and document preliminary failures
- [ ] Run a full held-out Persian benchmark on a GPU environment
- [x] Add an exact-prompt leakage check between training and evaluation
- [ ] Human-review and approve the candidate conversations
- [ ] Verify source-data rights, privacy and quality before reuse
- [ ] Expand the curated Persian chat dataset
- [ ] Benchmark base model on Persian prompts
- [ ] Run a small cloud-GPU LoRA pilot
- [ ] Evaluate and publish an adapter with a model card

## Data policy

Do not commit private conversations, personal data, unlicensed text, model weights, API keys, or raw source dumps. Preserve dataset provenance and license information. Only use data that is permitted for the intended training and redistribution.

Candidate data authored for this project is marked `review_status: draft`. It must be reviewed before its status is changed to `approved`. The held-out evaluation set must remain separate from all training data. Structural validation does not establish factual accuracy or linguistic quality.

## Dataset workflow

See [docs/dataset-spec.md](docs/dataset-spec.md) and [docs/dataset-review.md](docs/dataset-review.md).

Validate a candidate file:

```bash
python scripts/validate_chat_dataset.py data/curated/one_next_train_v0.1.jsonl
```

Require every record to have explicit approval before training:

```bash
python scripts/validate_chat_dataset.py data/curated/one_next_train_v0.1.jsonl --require-reviewed
```

Check for exact prompt overlap with evaluation data:

```bash
python scripts/check_dataset_leakage.py \
  --train data/curated/one_next_train_v0.1.jsonl \
  --eval data/eval/one_next_eval_v0.1.jsonl
```

## Name

**One Next / وان نکس**  
Initial slogan: **One Model. One Next Step.**


## Persian evaluation benchmark v0.2

A 100-conversation Persian evaluation draft is available at `data/eval/one_next_eval_v0.2.jsonl` (20 examples in each of five categories). All examples remain `draft` pending human review; do not use them for training. See `docs/evaluation-v0.2.md` for validation, model-run commands, and the scoring rubric. Use `scripts/create_score_sheet.py` to prepare human review CSV files and `scripts/summarize_scores.py` to summarize completed scores.


## Full GPU benchmark

The three-candidate v0.2 GPU run is prepared in `scripts/run_full_benchmark.sh`. Follow `docs/gpu-benchmark-v0.2.md`; the script requires a CUDA-enabled NVIDIA GPU and writes predictions plus a human-scoring CSV under `outputs/v0.2/`. The v0.2 evaluation records are still drafts and must receive human approval before results are treated as a final model-selection benchmark.
