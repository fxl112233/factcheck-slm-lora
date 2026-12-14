#!/usr/bin/env python3
"""Step 7: Compare 2-Stage (Base vs SFT) or N-Stage Ablation Eval Reports into Markdown Tables.

Usage:
  # 2-stage (v1 compatible):
  python scripts/07_compare_reports.py --base reports/base_eval.json --sft reports/sft_eval.json --out reports/comparison.md

  # Multi-stage ablation (v2.0):
  python scripts/07_compare_reports.py \
      --title "v2.0 OOD Hard-Stress Ablation (N=72, 3 Unseen Brands)" \
      --reports "Base-7B:reports/v2_base_ood.json" \
                "v1-SFT:reports/v1_sft_ood.json" \
                "v2-SFT(QLoRA):reports/v2_qlora_ood.json" \
                "v2-SFT+DPO:reports/v2_dpo_ood.json" \
      --out reports/v2_ablation_ood.md
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.metrics import render_ablation_markdown, render_comparison_markdown


def _parse_report_arg(spec: str) -> tuple[str, Path]:
    # Support Windows drive letters like "Label:E:\path\file.json" by splitting only on first colon
    if ":" not in spec:
        p = Path(spec)
        return p.stem, p
    label, path_str = spec.split(":", 1)
    return label.strip(), Path(path_str.strip())


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare Base vs SFT or Multi-Stage Ablation JSON reports.")
    parser.add_argument("--base", default="", help="Path to base_eval.json (2-stage mode)")
    parser.add_argument("--sft", default="", help="Path to sft_eval.json (2-stage mode)")
    parser.add_argument(
        "--reports",
        nargs="+",
        default=[],
        help="Multi-stage ablation specs in 'Label:path/to/eval.json' format",
    )
    parser.add_argument("--title", default="Multi-Stage Post-Training Ablation Report")
    parser.add_argument("--out", default="reports/comparison.md")
    args = parser.parse_args()

    if args.reports:
        entries = []
        for spec in args.reports:
            label, path = _parse_report_arg(spec)
            data = json.loads(path.read_text(encoding="utf-8"))
            entries.append((label, data["metrics"]))
        md = render_ablation_markdown(entries, title=args.title)
    elif args.base and args.sft:
        base_data = json.loads(Path(args.base).read_text(encoding="utf-8"))
        sft_data = json.loads(Path(args.sft).read_text(encoding="utf-8"))
        md = render_comparison_markdown(
            base_name=base_data.get("model", "base"),
            base_metrics=base_data["metrics"],
            sft_name=sft_data.get("model", "sft"),
            sft_metrics=sft_data["metrics"],
        )
    else:
        raise SystemExit("Provide either `--reports Label:path ...` or both `--base` and `--sft`.")

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(md, encoding="utf-8")
    print(md)


if __name__ == "__main__":
    main()
