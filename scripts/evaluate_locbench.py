#!/usr/bin/env python3
"""Score LocBench localization outputs."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
if SRC.exists():
    sys.path.insert(0, str(SRC))

from reponav.locbench.score import score_locbench


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate LocBench localization output JSONL.")
    parser.add_argument("--dataset", required=True, help="LocBench dataset JSONL.")
    parser.add_argument("--predictions", required=True, help="LocBench loc_outputs JSONL.")
    parser.add_argument("--output", default="", help="Optional output JSON path.")
    args = parser.parse_args()

    results, summary = score_locbench(Path(args.predictions), Path(args.dataset))
    payload = {"summary": summary, "results": results}
    if args.output:
        output = Path(args.output)
        output.parent.mkdir(parents=True, exist_ok=True)
        output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
