# Evaluation v0.2 — review notes

Date: 2026-12-19

## Scope

A content-level review was performed on all 100 records in `data/eval/one_next_eval_v0.2.jsonl`. This was a consistency and obvious-correctness pass, not an independent expert certification or a substitute for human review.

## Structure

- 100 conversations total.
- 20 records in each category: conversation, programming, reasoning, epistemic, and multi_turn.
- 120 user turns in total because each multi-turn record contains two user turns.
- All records remain `review_status: "draft"`.
- The evaluation set remains held out; it must not be copied into training data.

## Corrections made

1. **ev2-086 — Android exit behavior:** the previous reference speculated about what the button implementation was doing. It now avoids asserting an unobserved cause and asks for the relevant click-handler and navigation code.
2. **ev2-096 — Bearer authentication:** the reference now gives the concrete header shape, `Authorization: Bearer <TOKEN>`, and reminds the user not to expose the real token.

## Review observations

- The arithmetic and elementary reasoning references were checked for internal consistency; no obvious calculation error was found in this pass.
- The basic programming references were checked for common syntax and conceptual accuracy; they are intentionally introductory.
- Several answers are deliberately concise. A model should not be rewarded for adding unsupported details merely to sound comprehensive.
- Some items are low-difficulty and test basic instruction-following rather than advanced capability. This benchmark is a first baseline set, not a broad measure of general intelligence.
- The epistemic category tests uncertainty and source-awareness through static prompts; it does not test live browsing or factual freshness.
- Multi-turn items test whether the model uses the earlier user turn(s). The final assistant reference is the target answer; preceding dialogue remains available as context to the evaluator.

## Status and next gate

This review does **not** approve the benchmark for final model selection. All 100 records remain drafts until a human reviewer checks wording, expected answer scope, and category suitability. Before comparing models, run the full benchmark with identical generation settings and score outputs using the documented rubric. Do not start fine-tuning from this evaluation set.
