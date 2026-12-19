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
data/raw/            original datasets (not committed)
data/processed/      cleaned JSONL (not committed)
scripts/             inspection and conversion utilities
training/            training configuration and scripts (coming next)
```

## Current status

[ ] Inspect Latifi-ai-mini source schema  
[ ] Verify source-data rights, privacy and quality  
[ ] Build a clean Persian chat dataset  
[ ] Benchmark base model on Persian prompts  
[ ] Run a small cloud-GPU LoRA pilot  
[ ] Evaluate and publish an adapter with a model card

## Data policy

Do not commit private conversations, personal data, unlicensed text, model weights, API keys, or raw source dumps. Preserve dataset provenance and license information. Only use data that is permitted for the intended training and redistribution.

## Name

**One Next / وان نکس**  
Initial slogan: **One Model. One Next Step.**
