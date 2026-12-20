import argparse
import json
import sys
from pathlib import Path

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer


def read_records(path, limit=None, stratified=False):
    records = []
    with path.open(encoding="utf-8") as source:
        for line_number, raw in enumerate(source, start=1):
            if not raw.strip():
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{line_number}: invalid JSON: {error}") from error

            messages = record.get("messages")
            if not isinstance(messages, list) or len(messages) < 3:
                raise ValueError(f"{path}:{line_number}: expected a conversation with a reference answer")
            if messages[-1].get("role") != "assistant":
                raise ValueError(f"{path}:{line_number}: last message must be the reference assistant answer")
            if not any(item.get("role") == "user" for item in messages[:-1]):
                raise ValueError(f"{path}:{line_number}: no user prompt found")

            records.append({
                "id": record.get("id", f"line-{line_number}"),
                "category": record.get("category", "uncategorized"),
                "prompt_messages": messages[:-1],
                "reference": messages[-1]["content"],
            })
    if limit is None:
        return records
    if not stratified:
        return records[:limit]
    groups = {}
    for record in records:
        groups.setdefault(record["category"], []).append(record)
    selected = []
    depth = 0
    categories = sorted(groups)
    while len(selected) < limit:
        added = False
        for category in categories:
            if depth < len(groups[category]) and len(selected) < limit:
                selected.append(groups[category][depth])
                added = True
        if not added:
            break
        depth += 1
    return selected


def choose_device(name):
    if name == "auto":
        return "cuda" if torch.cuda.is_available() else "cpu"
    if name == "cuda" and not torch.cuda.is_available():
        raise RuntimeError("CUDA was requested but no CUDA GPU is available.")
    if name not in {"cpu", "cuda"}:
        raise ValueError("device must be auto, cpu, or cuda")
    return name


def make_inputs(tokenizer, messages, device):
    kwargs = {
        "tokenize": True,
        "add_generation_prompt": True,
        "return_tensors": "pt",
        "return_dict": True,
    }
    try:
        encoded = tokenizer.apply_chat_template(
            messages, enable_thinking=False, **kwargs
        )
    except TypeError as error:
        if "enable_thinking" not in str(error):
            raise
        encoded = tokenizer.apply_chat_template(messages, **kwargs)
    return {key: value.to(device) for key, value in encoded.items()}


def main():
    parser = argparse.ArgumentParser(
        description="Run a reproducible baseline generation pass on a held-out chat JSONL file."
    )
    parser.add_argument("--model", required=True, help="Hugging Face model repository ID")
    parser.add_argument("--input", type=Path, default=Path("data/eval/one_next_eval_v0.1.jsonl"))
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--device", choices=["auto", "cpu", "cuda"], default="auto")
    parser.add_argument("--max-new-tokens", type=int, default=180)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--top-p", type=float, default=0.8)
    parser.add_argument("--top-k", type=int, default=20)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--limit", type=int)
    parser.add_argument("--stratified-limit", type=int, help="Select a category-balanced subset of this total size")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"Evaluation file not found: {args.input}")
    if args.max_new_tokens < 1:
        raise SystemExit("--max-new-tokens must be positive")
    if args.temperature <= 0 or not 0 < args.top_p <= 1 or args.top_k < 0:
        raise SystemExit("Invalid sampling parameters")
    if args.output.exists() and not args.overwrite:
        raise SystemExit(f"Output already exists: {args.output} (pass --overwrite to replace it)")

    if args.limit is not None and args.stratified_limit is not None:
        raise SystemExit("Use only one of --limit or --stratified-limit")
    if args.stratified_limit is not None and args.stratified_limit < 1:
        raise SystemExit("--stratified-limit must be positive")
    records = read_records(
        args.input,
        args.stratified_limit if args.stratified_limit is not None else args.limit,
        stratified=args.stratified_limit is not None,
    )
    if not records:
        raise SystemExit("No evaluation records found")

    device = choose_device(args.device)
    torch.manual_seed(args.seed)
    if device == "cuda":
        torch.cuda.manual_seed_all(args.seed)
        dtype = torch.bfloat16 if torch.cuda.is_bf16_supported() else torch.float16
    else:
        dtype = torch.float32

    print(f"Loading {args.model} on {device} ({dtype})")
    tokenizer = AutoTokenizer.from_pretrained(args.model)
    model = AutoModelForCausalLM.from_pretrained(
        args.model,
        torch_dtype=dtype,
        low_cpu_mem_usage=True,
    ).to(device)
    model.eval()

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as destination:
        for index, record in enumerate(records, start=1):
            encoded = make_inputs(tokenizer, record["prompt_messages"], device)
            generation_kwargs = {
                "max_new_tokens": args.max_new_tokens,
                "do_sample": True,
                "temperature": args.temperature,
                "top_p": args.top_p,
                "top_k": args.top_k,
                "repetition_penalty": 1.05,
            }
            if tokenizer.pad_token_id is not None:
                generation_kwargs["pad_token_id"] = tokenizer.pad_token_id
            if tokenizer.eos_token_id is not None:
                generation_kwargs["eos_token_id"] = tokenizer.eos_token_id

            with torch.inference_mode():
                generated = model.generate(**encoded, **generation_kwargs)

            prompt_length = encoded["input_ids"].shape[1]
            new_tokens = generated[0, prompt_length:]
            prediction = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()

            result = {
                "id": record["id"],
                "category": record["category"],
                "model": args.model,
                "prompt_messages": record["prompt_messages"],
                "reference": record["reference"],
                "prediction": prediction,
                "generation": {
                    "seed": args.seed,
                    "temperature": args.temperature,
                    "top_p": args.top_p,
                    "top_k": args.top_k,
                    "max_new_tokens": args.max_new_tokens,
                    "thinking_enabled": False,
                },
            }
            destination.write(json.dumps(result, ensure_ascii=False) + "\n")
            destination.flush()
            print(f"[{index}/{len(records)}] {record['id']}")

    print(f"Saved {len(records)} predictions to {args.output}")
    print("Predictions require human review; this script does not assign quality scores.")


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        print(f"Evaluation failed: {error}", file=sys.stderr)
        raise
