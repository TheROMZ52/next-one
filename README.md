# One Next | وان نکس

**Persian-first conversational language model**

One Next is an experimental Persian-first LLM project. The initial strategy is supervised fine-tuning (SFT) of a small open-weight base model, with LoRA/QLoRA adapters.

## Project goals

- Persian-first conversational ability
- Small model footprint
- Reproducible dataset preparation and training
- Transparent evaluation before publishing model weights

## Initial model direction

The first candidate is **HuggingFaceTB/SmolLM2-135M-Instruct** for a lightweight pilot. It is not yet a final selection: Persian capability, tokenizer coverage, model-card terms, and compatibility must be evaluated before training. A small model may have limited reasoning and factual ability.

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
data/processed/      reviewed and normalized JSONL (not committed by default)
scripts/             inspection, conversion, and validation utilities
training/            training configuration and scripts (coming next)
docs/                project and dataset documentation
```

## Current status

- [x] Inspect Latifi-ai-mini source schema and audit data quality
- [x] Add safe archive extraction and flexible Q&A conversion utilities
- [x] Define the One Next conversation schema and initial behavior contract
- [x] Add a 21-example Persian starter corpus for schema and behavior testing
- [x] Add a JSONL conversation validator
- [ ] Verify source-data rights, privacy and quality before reuse
- [ ] Expand and review the curated Persian chat dataset
- [ ] Benchmark base model on Persian prompts
- [ ] Run a small cloud-GPU LoRA pilot
- [ ] Evaluate and publish an adapter with a model card

## Data policy

Do not commit private conversations, personal data, unlicensed text, model weights, API keys, or raw source dumps. Preserve dataset provenance and license information. Only use data that is permitted for the intended training and redistribution.

The starter corpus is a small development fixture, not a training-ready dataset. Every new source must be reviewed for quality, provenance, licensing, privacy, and duplication. Keep evaluation examples separate from training data.

## Name

**One Next / وان نکس**  
Initial slogan: **One Model. One Next Step.**
