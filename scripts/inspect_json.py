import argparse
import json
from pathlib import Path


def inspect(value, depth=0, limit=3):
    prefix = "  " * depth

    if isinstance(value, dict):
        print(f"{prefix}object: {len(value)} keys")
        for key, child in list(value.items())[:40]:
            preview = ""
            if isinstance(child, str):
                preview = f", chars={len(child)}, sample={child[:100]!r}"
            elif isinstance(child, (list, dict)):
                preview = f", size={len(child)}"

            print(f"{prefix}- {key!r}: {type(child).__name__}{preview}")

            if isinstance(child, (dict, list)) and depth < limit:
                inspect(child, depth + 1, limit)

    elif isinstance(value, list):
        print(f"{prefix}array: {len(value)} items")
        if value and depth < limit:
            inspect(value[0], depth + 1, limit)

    else:
        print(f"{prefix}{type(value).__name__}: {str(value)[:160]!r}")


def main():
    parser = argparse.ArgumentParser(
        description="Inspect a JSON dataset without assuming its schema."
    )
    parser.add_argument("input", type=Path)
    args = parser.parse_args()

    with args.input.open("r", encoding="utf-8") as file:
        data = json.load(file)

    print(f"Root type: {type(data).__name__}")
    inspect(data)


if __name__ == "__main__":
    main()
