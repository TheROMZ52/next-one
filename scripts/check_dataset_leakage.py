import argparse
import json
import re
from pathlib import Path


def normalize(text):
    text = text.replace("ي", "ی").replace("ك", "ک")
    return re.sub(r"\s+", " ", text).strip().casefold()


def load_prompts(path):
    prompts = {}
    with path.open(encoding="utf-8") as source:
        for line_number, raw in enumerate(source, start=1):
            if not raw.strip():
                continue
            record = json.loads(raw)
            for message in record.get("messages", []):
                if message.get("role") == "user":
                    prompt = normalize(message.get("content", ""))
                    if prompt:
                        prompts.setdefault(prompt, []).append(
                            f"{path}:{line_number}:{record.get('id', 'no-id')}"
                        )
    return prompts


def main():
    parser = argparse.ArgumentParser(
        description="Find exact normalized user-prompt overlap between train and eval."
    )
    parser.add_argument("--train", required=True, type=Path)
    parser.add_argument("--eval", required=True, type=Path)
    args = parser.parse_args()

    train = load_prompts(args.train)
    evaluation = load_prompts(args.eval)
    overlap = sorted(set(train) & set(evaluation))

    print(f"Train unique prompts: {len(train)}")
    print(f"Eval unique prompts: {len(evaluation)}")
    print(f"Overlapping prompts: {len(overlap)}")
    for prompt in overlap:
        print(f"- {prompt!r}")
        print(f"  train: {', '.join(train[prompt])}")
        print(f"  eval: {', '.join(evaluation[prompt])}")
    return 1 if overlap else 0


if __name__ == "__main__":
    raise SystemExit(main())
