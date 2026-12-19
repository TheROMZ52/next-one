# Latifi-ai-mini dataset audit

Source archive: `data/raw/learned.7z`  
Source project: https://huggingface.co/mohammadlatifipor/Latifi-ai-mini  
Audit date: 2026-12-19

## Structure

- Archive contains one file: `learned.json`.
- Extracted JSON size: 5,464,979 bytes.
- Root object contains `qa_pairs` with 18,262 records.
- Most records use `question` plus an `answers` array; 43 records also contain a singular `answer` field.

## Findings

- 9,400 records are synthetic filler: their question contains `سوال تصادفی` and their answer is `پاسخ تصادفی`.
- 41 records have an empty `answers` array; the singular `answer` fallback must be checked when converting.
- The raw file contains 23,375 answer entries, 8,575 distinct answer strings, and 568 duplicate question-answer pairs.
- Several questions have inconsistent or contradictory answers. For example, identity questions return multiple different assistant names and self-descriptions.
- Repeated generic answers and highly repetitive conversational examples are present.
- The dataset mixes Persian, English, code, HTML, and Kotlin examples; technical answers require a separate correctness review.

After excluding the 9,400 placeholder records, resolving the singular `answer` fallback, normalizing Persian text, and deduplicating pairs, the converter produces 13,376 unique question-answer pairs. This is a structural count, not a quality-approved training count.

## Recommendation

Do not use the raw dataset directly for fine-tuning. Keep the archive for provenance, exclude placeholder rows, normalize and deduplicate, then manually review identity/persona conflicts and technical answers. Use a held-out Persian evaluation set before deciding whether any portion belongs in One Next training.

## Reproduction

```bash
python -m pip install -r requirements.txt
python scripts/extract_7z.py data/raw/learned.7z --output data/raw/latifi_extracted
python scripts/inspect_json.py data/raw/latifi_extracted/learned.json
python scripts/prepare_pairs.py --input data/raw/latifi_extracted/learned.json --output data/processed/latifi_review.jsonl --list-key qa_pairs --question-key question --answers-key answers --answer-key answer --exclude-question-contains "سوال تصادفی" --exclude-answer-equals "پاسخ تصادفی"
```

The generated JSONL is for review only. It is not approved training data.
