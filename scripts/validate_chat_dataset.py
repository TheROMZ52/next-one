import argparse
import json
from pathlib import Path


ALLOWED_ROLES = {"system", "user", "assistant"}


def validate_record(record, line_number):
    errors = []
    if not isinstance(record, dict):
        return ["record must be a JSON object"]
    messages = record.get("messages")
    if not isinstance(messages, list) or len(messages) < 2:
        return ["messages must be a list with at least two entries"]

    roles = []
    for index, message in enumerate(messages):
        if not isinstance(message, dict):
            errors.append(f"message {index} must be an object")
            continue
        role = message.get("role")
        content = message.get("content")
        roles.append(role)
        if role not in ALLOWED_ROLES:
            errors.append(f"message {index} has unsupported role: {role!r}")
        if not isinstance(content, str) or not content.strip():
            errors.append(f"message {index} has empty or non-string content")

    if roles.count("user") == 0 or roles.count("assistant") == 0:
        errors.append("each conversation needs user and assistant messages")
    if roles and roles[0] not in {"system", "user"}:
        errors.append("conversation must start with system or user")
    if roles and roles[-1] != "assistant":
        errors.append("conversation must end with assistant")
    for previous, current in zip(roles, roles[1:]):
        if previous == current and current in {"user", "assistant"}:
            errors.append(f"adjacent {current} messages should be merged")
            break
    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate One Next chat JSONL data.")
    parser.add_argument("input", type=Path)
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"File not found: {args.input}")

    total = valid = 0
    seen = set()
    duplicates = 0
    with args.input.open(encoding="utf-8") as source:
        for line_number, raw in enumerate(source, start=1):
            if not raw.strip():
                print(f"Line {line_number}: blank lines are not allowed")
                total += 1
                continue
            total += 1
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as error:
                print(f"Line {line_number}: invalid JSON: {error}")
                continue

            errors = validate_record(record, line_number)
            if errors:
                for error in errors:
                    print(f"Line {line_number}: {error}")
                continue

            signature = json.dumps(record["messages"], ensure_ascii=False, sort_keys=True)
            if signature in seen:
                duplicates += 1
                print(f"Line {line_number}: duplicate conversation")
                continue
            seen.add(signature)
            valid += 1

    print(f"Total lines: {total}")
    print(f"Valid conversations: {valid}")
    print(f"Duplicate conversations: {duplicates}")
    print(f"Invalid lines: {total - valid - duplicates}")
    raise SystemExit(0 if total == valid else 1)


if __name__ == "__main__":
    main()
