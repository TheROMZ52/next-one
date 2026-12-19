import argparse
import csv
from collections import defaultdict
from pathlib import Path

SCORE_FIELDS = ["relevance_0_2", "persian_fluency_0_2", "correctness_0_2", "context_retention_0_2", "calibration_0_2"]

def main():
    parser = argparse.ArgumentParser(description="Summarize manually scored One Next model outputs.")
    parser.add_argument("scores", type=Path)
    args = parser.parse_args()
    groups = defaultdict(list)
    with args.scores.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            values = []
            for field in SCORE_FIELDS:
                raw = row.get(field, "").strip()
                if raw == "":
                    values = []
                    break
                value = int(raw)
                if value not in (0, 1, 2):
                    raise SystemExit(f"Invalid {field}={raw!r}; scores must be 0, 1, or 2")
                values.append(value)
            if values:
                groups[(row.get("model", "unknown"), row.get("category", "uncategorized"))].append(values)
    if not groups:
        raise SystemExit("No fully scored rows found. Fill all five score columns first.")
    print("model | category | n | relevance | fluency | correctness | context | calibration | total/10")
    for (model, category), rows in sorted(groups.items()):
        means = [sum(r[i] for r in rows) / len(rows) for i in range(5)]
        print(f"{model} | {category} | {len(rows)} | " + " | ".join(f"{v:.2f}" for v in means) + f" | {sum(means):.2f}")

if __name__ == "__main__":
    main()
