#!/usr/bin/env python3
"""Build v3.5 cold-start SFT messages from v2.5 train and validation rows only."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.schema import format_chat_messages

_CHECK = {
    "none": "核对后符合约定",
    "numeric_conflict": "核对数值与单位后发现冲突",
    "expired_id": "核对凭证有效性",
    "fake_sku": "核对在售型号",
    "scope_swap": "核对指标口径",
    "overgeneralization": "核对适用范围",
    "uncovered": "缺少依据，无法核实",
}


def _evidence_clause(row: dict[str, Any]) -> str:
    tag = f"[{row['gold_evidence_id']}]"
    lines = [line.strip() for line in row["truth_base"].splitlines() if line.strip().startswith(tag)]
    if len(lines) != 1:
        raise ValueError(f"Expected one matching {tag} line for {row['id']}")
    # v2.5 appends the applicable condition and value to the cited line.
    return lines[0][len(tag):].strip().rstrip("。").rsplit("。", 1)[-1]


def build_think(row: dict[str, Any]) -> str:
    evidence_id = row["gold_evidence_id"]
    if evidence_id == "NONE":
        finding = "逐条核对后没有找到对应依据，证据记为 NONE。"
    else:
        finding = f"[{evidence_id}] 载明：{_evidence_clause(row)}。"
    think = (
        f"1. 只核验{row['brand_name']}的官方条款，排除竞品信息。"
        f"2. {finding}"
        f"3. {_CHECK[row['gold_error_type']]}：{row['gold_rationale']}"
    )
    if not 40 <= len(think) <= 180:
        raise ValueError(f"Unexpected verification length for {row['id']}: {len(think)}")
    return think


def build_think_compute_first(row: dict[str, Any]) -> str:
    evidence_id = row["gold_evidence_id"]
    think = f"1. 核验主体：{row['brand_name']}（排除竞品干扰）。"
    if evidence_id == "NONE":
        think += (
            "2. 遍历官方条款，未检索到与声明对应的适用条款，证据记为 NONE。"
            "3. 依据比对结果判定：Unverifiable（uncovered）。"
        )
    else:
        think += (
            f"2. 官方[{evidence_id}]载明：{_evidence_clause(row)}。比对声明：{row['gold_rationale']}"
            f"3. 综合结论：{row['gold_verdict']}（{row['gold_error_type']}）。"
        )
    if not 35 <= len(think) <= 210:
        raise ValueError(f"Unexpected verification length for {row['id']}: {len(think)}")
    return think


_THINK_BUILDERS = {"conclude_first": build_think, "compute_first": build_think_compute_first}


def build_coldstart_row(row: dict[str, Any], cot_style: str = "conclude_first") -> dict[str, Any]:
    if row["sample_type"] != "factcheck":
        return row
    gold = {key: row[f"gold_{key}"] for key in ("verdict", "evidence_id", "error_type", "rationale")}
    target = json.dumps(gold, ensure_ascii=False, separators=(",", ":"))
    think = _THINK_BUILDERS[cot_style](row)
    messages = format_chat_messages(
        brand_name=row["brand_name"], truth_base=row["truth_base"], claim=row["claim"],
        system_prompt_mode="cot", verdict_json=f"<think>{think}</think>\n{target}",
    )
    return {**row, "messages": messages}


def main() -> None:
    parser = argparse.ArgumentParser(description="Build v3.5 CoT cold-start SFT datasets.")
    parser.add_argument("--cot-style", choices=_THINK_BUILDERS, default="conclude_first")
    parser.add_argument("--suffix", default="", help="Output filename suffix (default _v2 for compute_first)")
    parser.add_argument("--dry-run", action="store_true", help="Build and verify both splits without writing")
    args = parser.parse_args()
    suffix = args.suffix or ("_v2" if args.cot_style == "compute_first" else "")

    splits = ROOT / "data/splits"
    manifest = json.loads((splits / "manifest_v25.json").read_text(encoding="utf-8"))
    held_out = set(manifest["brand_groups"]["test_v25_antishortcut"])
    outputs = {}
    for split in ("train", "val"):
        path = splits / f"{split}_v25.jsonl"
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]
        overlap = held_out.intersection(row.get("brand_code") for row in rows)
        if overlap or not held_out:
            raise AssertionError(f"ANTI-LEAKAGE: invalid holdout or overlapping {split} brands: {sorted(overlap)}")
        output_path = splits / f"{split}_v35_cot_coldstart{suffix}.jsonl"
        outputs[output_path] = [build_coldstart_row(row, args.cot_style) for row in rows]
        print(f"[coldstart] {split} rows={len(rows)} factcheck={sum(r['sample_type'] == 'factcheck' for r in rows)}")
    if args.dry_run:
        print("[dry-run] Both cold-start splits validated with zero held-out brand overlap.")
        return

    for path, rows in outputs.items():
        with path.open("w", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
        print(f"[done] Wrote {path}")


if __name__ == "__main__":
    main()
