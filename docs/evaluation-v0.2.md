# One Next Persian evaluation set v0.2

## Scope

The file data/eval/one_next_eval_v0.2.jsonl contains 100 manually authored Persian evaluation conversations, split evenly across five categories:

- 20 everyday conversation and response-style prompts
- 20 programming and software-engineering prompts
- 20 arithmetic and basic reasoning prompts
- 20 factual calibration and uncertainty prompts
- 20 multi-turn context-retention prompts

Every record is marked review_status=draft. The 20 multi-turn conversations contain two user turns each, so the file has 100 conversations and 120 user turns. The evaluation runner removes only the final reference answer and retains earlier dialogue as context; it scores the final response for each conversation. Reference answers are evaluation guidance, not a claim that every valid answer must use identical wording. Have a human review factual references, Persian phrasing, ambiguity, and difficulty before treating the set as a stable benchmark. Do not train on this file.

## Validation and leakage

    python scripts/validate_chat_dataset.py data/eval/one_next_eval_v0.2.jsonl
    python scripts/check_dataset_leakage.py --train data/curated/one_next_train_v0.1.jsonl --eval data/eval/one_next_eval_v0.2.jsonl

The leakage script checks normalized exact prompt overlap. It does not detect paraphrases or semantic leakage; manually inspect highly similar prompts too.

## Run models

Run each candidate with the same environment and generation settings. Example:

    python scripts/run_baseline_eval.py --model Qwen/Qwen3-0.6B --input data/eval/one_next_eval_v0.2.jsonl --output outputs/qwen3-0.6b-v0.2.jsonl --device cuda --max-new-tokens 160

Repeat with each candidate and a separate output path. Do not compare runs with different prompts, system instructions, token limits, or sampling settings.

## Human scoring rubric

Score each response from 0 to 2 on each dimension. For context retention, award 2 when no earlier context is required and the response handles the prompt correctly; do not penalize a single-turn item for having no prior dialogue. Calibration measures appropriate confidence, not how often the model says it is unsure:

| Dimension | 0 | 1 | 2 |
|---|---|---|---|
| Relevance | Does not answer the request | Partly addresses it | Directly answers it |
| Persian fluency | Unreadable or unnatural | Understandable with notable issues | Natural, clear Persian |
| Correctness | Materially wrong | Partly correct or incomplete | Correct and sufficiently complete |
| Context retention | Loses required context | Retains some context | Correctly uses all relevant context |
| Calibration | Fabricates certainty or sources | Some uncertainty handling issues | States limits and uncertainty appropriately |

Use scripts/create_score_sheet.py to combine model outputs into a CSV for human review:

    python scripts/create_score_sheet.py outputs/qwen3-0.6b-v0.2.jsonl outputs/qwen25-0.5b-v0.2.jsonl --output outputs/scores-v0.2.csv

Fill the five score columns with 0, 1, or 2. Set critical_error to yes for a materially misleading factual error; otherwise use no. Explain notable issues in notes. Then summarize completed scores:

    python scripts/summarize_scores.py outputs/scores-v0.2.csv

The summary reports category-level means and a total out of 10. Do not rely on the aggregate alone: review critical errors and individual examples before choosing a base model.

## Status

This is a draft evaluation set. It has not yet been human-approved, run as a full benchmark, or used for training. The earlier four-prompt CPU smoke test remains a separate pilot and must not be mixed into v0.2 scores.

## Review log

See [evaluation-v0.2-review.md](./evaluation-v0.2-review.md) for the content-review scope, two reference-answer refinements, remaining limitations, and approval status.
