import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ALLOWED_ROLES = {"system", "user", "assistant"}
ALLOWED_REVIEW_STATUSES = {"draft", "approved", "rejected"}


def normalize(text):
    text = text.replace("ي", "ی").replace("ك", "ک")
    return re.sub(r"\s+", " ", text).strip()


def validate_record(record, line_number, require_reviewed=False):
    errors = []
    if not isinstance(record, dict):
        return ["record must be a JSON object"]

    messages = record.get("messages")
    if not isinstance(messages, list) or len(messages) < 2:
        return ["messages must contain at least one user and one assistant message"]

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
        elif len(content) > 20000:
            errors.append(f"message {index} exceeds 20000 characters")

    if roles.count("user") == 0 or roles.count("assistant") == 0:
        errors.append("conversation needs user and assistant messages")
    if roles and roles[0] not in {"system", "user"}:
        errors.append("conversation must start with system or user")
    if "system" in roles[1:]:
        errors.append("system message is only allowed at the beginning")
    if roles and roles[-1] != "assistant":
        errors.append("conversation must end with assistant")

    dialogue_roles = [role for role in roles if role != "system"]
    for index, role in enumerate(dialogue_roles):
        expected = "user" if index % 2 == 0 else "assistant"
        if role != expected:
            errors.append("dialogue roles must alternate user and assistant")
            break

    if record.get("id") is not None and not str(record["id"]).strip():
        errors.append("id cannot be empty")
    status = record.get("review_status")
    if status is not None and status not in ALLOWED_REVIEW_STATUSES:
        errors.append(f"unsupported review_status: {status!r}")
    if require_reviewed and status != "approved":
        errors.append("record is not approved for training")

    return errors


def main():
    parser = argparse.ArgumentParser(description="Validate One Next chat JSONL data.")
    parser.add_argument("input", type=Path)
    parser.add_argument("--require-reviewed", action="store_true",
                        help="fail unless every record has review_status=approved")
    args = parser.parse_args()

    if not args.input.is_file():
        raise SystemExit(f"File not found: {args.input}")

    total = valid = duplicates = invalid = unreviewed = 0
    seen_records = set()
    seen_ids = set()
    categories = Counter()

    with args.input.open(encoding="utf-8") as source:
        for line_number, raw in enumerate(source, start=1):
            total += 1
            if not raw.strip():
                print(f"Line {line_number}: blank lines are not allowed")
                invalid += 1
                continue
            try:
                record = json.loads(raw)
            except json.JSONDecodeError as error:
                print(f"Line {line_number}: invalid JSON: {error}")
                invalid += 1
                continue

            errors = validate_record(record, line_number, args.require_reviewed)
            if errors:
                for error in errors:
                    print(f"Line {line_number}: {error}")
                invalid += 1
                continue

            record_id = record.get("id")
            if record_id is not None:
                if record_id in seen_ids:
                    print(f"Line {line_number}: duplicate id {record_id!r}")
                    duplicates += 1
                    continue
                seen_ids.add(record_id)

            canonical = json.dumps(
                [{"role": m["role"], "content": normalize(m["content"])}
                 for m in record["messages"]],
                ensure_ascii=False, sort_keys=True
            )
            if canonical in seen_records:
                print(f"Line {line_number}: duplicate conversation")
                duplicates += 1
                continue
            seen_records.add(canonical)
            valid += 1
            categories[record.get("category", "uncategorized")] += 1
            if record.get("review_status") != "approved":
                unreviewed += 1

    print(f"Total lines: {total}")
    print(f"Valid conversations: {valid}")
    print(f"Duplicate records: {duplicates}")
    print(f"Invalid records: {invalid}")
    print(f"Not approved for training: {unreviewed}")
    print("Categories:")
    for category, count in sorted(categories.items()):
        print(f"  {category}: {count}")

    return 0 if total == valid else 1


if __name__ == "__main__":
    sys.exit(main())
