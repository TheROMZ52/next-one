# Dataset review workflow

## Current candidate batch

- Training candidates: `data/curated/one_next_train_v0.1.jsonl`
- Held-out evaluation candidates: `data/eval/one_next_eval_v0.1.jsonl`
- Current review state: `draft`; these records are not yet approved for training.

The examples in this batch were authored for this repository. They are candidate material, not independently fact-checked or human-approved data. A structural validator cannot certify factual accuracy, usefulness, or linguistic naturalness.

## Review checklist

For every record, a reviewer should confirm:

1. The answer directly addresses the prompt and contains no unsupported claims.
2. Persian phrasing is natural and technically correct.
3. Code snippets are syntactically valid and safe to run.
4. The example teaches a useful behavior rather than memorizing a one-off phrase.
5. The conversation does not contradict the One Next identity or behavior contract.
6. No private, identifying, or unlicensed source material is included.

Change `review_status` from `draft` to `approved` only after review. Use `rejected` for records that should not enter the corpus. The validator's `--require-reviewed` flag is a gate, not a substitute for review.

## Keep evaluation separate

Never concatenate the evaluation file into the training file. Run the exact-prompt overlap check before any training run:

```bash
python scripts/check_dataset_leakage.py \
  --train data/curated/one_next_train_v0.1.jsonl \
  --eval data/eval/one_next_eval_v0.1.jsonl
```

This catches exact normalized prompt overlap; it does not detect paraphrases or semantic leakage. Review near-duplicates manually.

## Validation commands

```bash
python scripts/validate_chat_dataset.py data/curated/one_next_train_v0.1.jsonl
python scripts/validate_chat_dataset.py data/eval/one_next_eval_v0.1.jsonl
python scripts/validate_chat_dataset.py data/curated/one_next_train_v0.1.jsonl --require-reviewed
```

The last command is expected to fail until every training candidate has been reviewed and explicitly approved.
