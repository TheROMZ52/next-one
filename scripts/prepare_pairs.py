import argparse
import json
import re
from pathlib import Path


def normalize_fa(value):
    text = str(value).replace("ي", "ی").replace("ك", "ک")
    text = re.sub(r"[ \\t]+", " ", text)
    text = re.sub(r"\\n{3,}", "\\n\\n", text)
    return text.strip()


def select_records(data, list_key=None):
    if isinstance(data, list):
        return data
    if isinstance(data, dict) and list_key:
        current = data
        for part in list_key.split("."):
            current = current[part]
        if not isinstance(current, list):
            raise ValueError("--list-key must point to a list")
        return current
    if isinstance(data, dict):
        list_fields = [key for key, value in data.items() if isinstance(value, list)]
        if len(list_fields) == 1:
            return data[list_fields[0]]
        raise ValueError("Cannot safely choose a list. Pass --list-key.")
    raise ValueError("JSON root must be a list or an object containing a list")


def get_answers(record, answers_key, answer_key):
    values = record.get(answers_key, []) if answers_key else []
    if isinstance(values, str):
        values = [values]
    if not isinstance(values, list):
        values = []
    answers = [normalize_fa(value) for value in values if normalize_fa(value)]
    if not answers and answer_key:
        fallback = normalize_fa(record.get(answer_key, ""))
        if fallback:
            answers = [fallback]
    return answers


def main():
    parser = argparse.ArgumentParser(description="Convert question/answer data to chat JSONL.")
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--question-key", default="question")
    parser.add_argument("--answers-key", default="answers")
    parser.add_argument("--answer-key", default="answer")
    parser.add_argument("--list-key")
    parser.add_argument("--max-chars", type=int, default=12000)
    parser.add_argument("--exclude-question-contains", action="append", default=[])
    parser.add_argument("--exclude-answer-equals", action="append", default=[])
    args = parser.parse_args()

    data = json.loads(args.input.read_text(encoding="utf-8"))
    records = select_records(data, args.list_key)
    excluded_questions = [normalize_fa(value) for value in args.exclude_question_contains]
    excluded_answers = {normalize_fa(value) for value in args.exclude_answer_equals}
    args.output.parent.mkdir(parents=True, exist_ok=True)

    seen = set()
    written = skipped = duplicates = filtered = 0
    with args.output.open("w", encoding="utf-8") as output:
        for record in records:
            if not isinstance(record, dict):
                skipped += 1
                continue
            question = normalize_fa(record.get(args.question_key, ""))
            answers = get_answers(record, args.answers_key, args.answer_key)
            if not question or len(question) > args.max_chars:
                skipped += 1
                continue
            if any(term in question for term in excluded_questions):
                filtered += 1
                continue
            for answer in answers:
                if not answer or len(answer) > args.max_chars:
                    skipped += 1
                    continue
                if answer in excluded_answers:
                    filtered += 1
                    continue
                pair = (question, answer)
                if pair in seen:
                    duplicates += 1
                    continue
                seen.add(pair)
                item = {"messages": [
                    {"role": "user", "content": question},
                    {"role": "assistant", "content": answer},
                ]}
                output.write(json.dumps(item, ensure_ascii=False) + "\\n")
                written += 1

    print(f"Input records: {len(records)}")
    print(f"Written pairs: {written}")
    print(f"Filtered placeholders: {filtered}")
    print(f"Skipped invalid/empty values: {skipped}")
    print(f"Duplicates removed: {duplicates}")
    print(f"Output: {args.output}")


if __name__ == "__main__":
    main()
