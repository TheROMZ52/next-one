import argparse
from pathlib import Path, PurePosixPath

import py7zr


def main():
    parser = argparse.ArgumentParser(description="Safely extract a 7z archive.")
    parser.add_argument("archive", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    with py7zr.SevenZipFile(args.archive, mode="r") as archive:
        for name in archive.getnames():
            path = PurePosixPath(name)
            if path.is_absolute() or ".." in path.parts:
                raise ValueError(f"Unsafe archive path: {name}")
        args.output.mkdir(parents=True, exist_ok=True)
        archive.extractall(path=args.output)

    print(f"Extracted to: {args.output}")


if __name__ == "__main__":
    main()
