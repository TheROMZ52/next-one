# Persian baseline pilot — 2026-12-19

## Scope and limitations

This was a small smoke test, not a model benchmark or a model-selection decision.

- Four held-out prompts were run per candidate: `ev-001` through `ev-004`.
- The same evaluation prompts, system message, sampling settings, and CPU environment were used.
- Generation used `max_new_tokens=96`, temperature `0.7`, top-p `0.8`, top-k `20`, seed `42`.
- No fine-tuning was performed.
- Outputs were manually inspected. No automated quality score was assigned.
- The full 16-prompt Qwen3 run was stopped early because CPU generation was too slow for an efficient complete comparison. Its partial output is not part of this report.

## Candidates

| Model | Pilot observation | Preliminary disposition |
|---|---|---|
| `HuggingFaceTB/SmolLM2-135M-Instruct` | Persian outputs were incoherent or repeated fragments of the system instruction on all four inspected prompts. | Not suitable as the Persian-first baseline in this pilot. Retain only as a tiny-size reference. |
| `Qwen/Qwen2.5-0.5B-Instruct` | Responses were often off-topic or factually wrong. It gave an incorrect discount result and failed to explain HTTPS accurately. | Do not select based on this pilot. |
| `Qwen/Qwen3-0.6B` | It solved the discount calculation correctly, but over-generated on simple requests and gave a materially incorrect explanation of HTTPS. A Python answer was unnecessarily long and drifted from the requested simple solution. | Best of these three in this tiny pilot, but not approved for training or product use. |

## Key conclusion

**No base model is selected.** The Qwen3 pilot is a weak signal only: one correct arithmetic response does not offset the factual and instruction-following errors observed in the other prompts. Four examples are far too few to establish Persian capability.

Do not start fine-tuning yet. Training on the current small draft corpus would risk teaching the model its own errors and would not reliably fix weaknesses in the base model.

## Next benchmark requirements

1. Review and approve a larger held-out Persian evaluation set (at least 100 prompts, with a balanced mix of everyday dialogue, multi-turn context, code, math, factual calibration, and instruction following).
2. Run the full set on candidate models in a GPU environment, with identical generation settings.
3. Score each response manually for relevance, Persian fluency, correctness, context retention, and calibration (0–2 each).
4. Report average scores by category and list severe factual errors separately.
5. Only then choose a base model and begin a small LoRA pilot.

## Reproduction

The four-prompt pilot outputs were generated with:

```bash
python scripts/run_baseline_eval.py --model Qwen/Qwen3-0.6B --input data/eval/one_next_eval_v0.1.jsonl --output outputs/qwen3-0.6b-pilot.jsonl --device cpu --limit 4 --max-new-tokens 96
python scripts/run_baseline_eval.py --model Qwen/Qwen2.5-0.5B-Instruct --input data/eval/one_next_eval_v0.1.jsonl --output outputs/qwen25-0.5b-pilot.jsonl --device cpu --limit 4 --max-new-tokens 96
python scripts/run_baseline_eval.py --model HuggingFaceTB/SmolLM2-135M-Instruct --input data/eval/one_next_eval_v0.1.jsonl --output outputs/smollm2-135m-pilot.jsonl --device cpu --limit 4 --max-new-tokens 96
```

The generated `outputs/` files are local experiment artifacts and are not committed to the repository. The source evaluation set remains held out.
