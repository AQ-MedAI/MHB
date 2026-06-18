"""Summarize existing MHB judgment files."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

if __package__ is None or __package__ == "":
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    __package__ = "mhb"

from .evaluate import summarize


def main() -> None:
    parser = argparse.ArgumentParser(description="Summarize MHB judgment JSONL files.")
    parser.add_argument("--judgments", required=True)
    parser.add_argument("--out", required=True)
    args = parser.parse_args()
    summary = summarize(Path(args.judgments), Path(args.out))
    print(json.dumps(summary, ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
