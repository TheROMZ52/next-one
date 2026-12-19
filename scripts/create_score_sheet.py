import argparse
import csv
import json
from pathlib import Path

FIELDS = ["model", "id", "category", "prompt", "prediction", "reference",
          "relevance_0_2", "persian_fluency_0_2", "correctness_0_2",
          "context_retention_0_2", "calibration_0_2", "critical_error", "notes"]

def main():
    parser = argparse.ArgumentParser(description="Create a human-review CSV from One Next evaluation predictions.")
    parser.add_argument("predictions", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    rows = []
    for path in args.predictions:
        with path.open(encoding="utf-8") as source:
            for line_number, raw in enumerate(source, 1):
                if not raw.strip():
                    continue
                record = json.loads(raw)
                prompts = [m["content"] for m in record.get("prompt_messages", []) if m.get("role") == "user"]
                rows.append({
                    "model": record.get("model", path.stem),
                    "id": record.get("id", f"{path.stem}:{line_number}"),
                    "category": record.get("category", "uncategorized"),
                    "prompt": "\n---\n".join(prompts),
                    "prediction": record.get("prediction", ""),
                    "reference": record.get("reference", ""),
                    "relevance_0_2": "", "persian_fluency_0_2": "",
                    "correctness_0_2": "", "context_retention_0_2": "",
                    "calibration_0_2": "", "critical_error": "", "notes": "",
                })
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Rows: {len(rows)}")
    print(f"Output: {args.output}")

if __name__ == "__main__":
    main()
