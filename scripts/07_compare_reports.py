#!/usr/bin/env python3
"""Step 7: Compare Base vs Fine-Tuned JSON Eval Reports into a Resume/README Markdown Table."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.metrics import render_comparison_markdown


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare Base vs SFT evaluation JSON reports.")
    parser.add_argument("--base", required=True, help="Path to base_eval.json")
    parser.add_argument("--sft", required=True, help="Path to sft_eval.json")
    parser.add_argument("--out", default="reports/comparison.md")
    args = parser.parse_args()

    base_data = json.loads(Path(args.base).read_text(encoding="utf-8"))
    sft_data = json.loads(Path(args.sft).read_text(encoding="utf-8"))

    md = render_comparison_markdown(
        base_name=base_data.get("model", "base"),
        base_metrics=base_data["metrics"],
        sft_name=sft_data.get("model", "sft"),
        sft_metrics=sft_data["metrics"],
    )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
