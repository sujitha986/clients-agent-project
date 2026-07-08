from __future__ import annotations

import argparse
import json
from pathlib import Path

from .router import analyze_file


def main() -> None:
    parser = argparse.ArgumentParser(description="Process FNOL insurance claim documents.")
    parser.add_argument("input", help="Path to a .txt/.pdf file or a directory containing documents.")
    parser.add_argument("--output", "-o", help="Optional path to write JSON results.")
    args = parser.parse_args()

    input_path = Path(args.input)
    results = _process_input(input_path)
    payload = results[0]["analysis"] if len(results) == 1 else results
    output_json = json.dumps(payload, indent=2)

    if args.output:
        Path(args.output).write_text(output_json, encoding="utf-8")
    else:
        print(output_json)


def _process_input(input_path: Path) -> list[dict]:
    if input_path.is_dir():
        files = sorted(
            path for path in input_path.iterdir() if path.suffix.lower() in {".txt", ".pdf"}
        )
    else:
        files = [input_path]

    if not files:
        raise SystemExit("No .txt or .pdf FNOL documents found.")

    results = []
    for file_path in files:
        analysis = analyze_file(file_path).to_assessment_json()
        results.append({"file": str(file_path), "analysis": analysis})
    return results


if __name__ == "__main__":
    main()
