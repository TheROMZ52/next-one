# One Next conversation dataset specification

## Purpose

This document defines the first curated conversation format for One Next. The starter file is a schema and behavior pilot, not a sufficient training corpus and not a claim that the examples are factually exhaustive.

## Format

Use UTF-8 JSON Lines (one JSON object per line). Each object contains a `messages` array with messages shaped as:

```json
{
  "messages": [
    {"role": "system", "content": "Assistant behavior instructions"},
    {"role": "user", "content": "User prompt"},
    {"role": "assistant", "content": "Assistant response"}
  ]
}
```

Allowed roles are `system`, `user`, and `assistant`. A conversation must contain at least one user and one assistant message and end with an assistant message. Merge adjacent messages with the same user or assistant role.

## Initial behavior contract

- Persian-first, natural contemporary Persian.
- Stable identity: the assistant is always One Next / وان نکس.
- Be concise by default; expand when the task needs detail.
- Do not fabricate facts, sources, tool use, or capabilities.
- State uncertainty and ask a focused clarification when needed.
- Preserve code, identifiers, commands, and technical names exactly.
- Explain technical concepts accurately and at the user's level.
- Do not include personal data or private conversations without explicit rights and consent.

## Data quality rules

1. Every answer must directly address its prompt.
2. Remove placeholders, random filler, copied spam, and exact duplicates.
3. Resolve contradictory identity and persona examples before training.
4. Check technical answers against reliable documentation.
5. Keep evaluation examples separate from training examples.
6. Record provenance, license, language, review status, and any transformations for every source.
7. Do not treat the number of rows as a quality score.

## Starter corpus

`data/seed/one_next_seed.jsonl` contains a small set of manually authored examples to test the schema and initial behavior contract. It is not large or diverse enough to train a useful model. Expand it only through reviewed examples and licensed sources.

## Validation

Run:

```bash
python scripts/validate_chat_dataset.py data/seed/one_next_seed.jsonl
```

The validator checks JSONL syntax, message roles, conversation boundaries, empty content, adjacent same-role messages, and exact duplicate conversations.
