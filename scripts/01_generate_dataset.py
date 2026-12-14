#!/usr/bin/env python3
"""Step 1: Generate clean-room anti-leakage splits (and optional Teacher LLM distillation expansion).

Usage:
  # Mode A (offline zero-API baseline dataset, ready for immediate QLoRA run):
  python scripts/01_generate_dataset.py --out-dir data/splits

  # Mode B (scale training set via any OpenAI-compatible Teacher LLM, e.g. DeepSeek / Qwen-Max):
  python scripts/01_generate_dataset.py --out-dir data/splits \
      --teacher-base-url https://api.deepseek.com/v1 \
      --teacher-api-key $DEEPSEEK_API_KEY \
      --teacher-model deepseek-chat \
      --paraphrase-multiplier 3
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.data_pipeline import build_clean_splits, deduplicate_samples
from factcheck_slm.hard_data import build_v2_production_splits
from factcheck_slm.schema import FactCheckVerdict, format_chat_messages, parse_verdict_json


def _distill_paraphrases_for_train(
    *,
    train_path: Path,
    base_url: str,
    api_key: str,
    model: str,
    multiplier: int,
    max_source_rows: int = 120,
) -> int:
    """Expand `train.jsonl` with Teacher-generated realistic colloquial phrasings + rejection filtering."""
    rows = [json.loads(ln) for ln in train_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    fact_rows = [r for r in rows if r.get("sample_type") == "factcheck"][:max_source_rows]
    expanded: list[dict[str, Any]] = list(rows)
    added = 0

    url = base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}

    with httpx.Client(timeout=60.0) as client:
        for row in fact_rows:
            prompt = (
                f"请将下面这条待核验声明改写成 {multiplier} 条风格不同、更贴近真实公网大模型回答（如测评总结、对比推荐、问答口吻）的变体，"
                f"要求**严格保持核心事实真伪与原判定标签 `{row['gold_verdict']}` 完全不变**。\n"
                f"官方事实基准：\n{row['truth_base']}\n\n"
                f"原始声明：{row['claim']}\n"
                f"原标签：{row['gold_verdict']}（evidence_id={row['gold_evidence_id']}, error_type={row['gold_error_type']}）\n\n"
                '输出严格 JSON：{"variants":[{"claim":"...","rationale":"不超过60字的精准依据"}]}'
            )
            try:
                resp = client.post(
                    url,
                    headers=headers,
                    json={
                        "model": model,
                        "temperature": 0.7,
                        "response_format": {"type": "json_object"},
                        "messages": [
                            {"role": "system", "content": "你是企业事实核验训练数据构造专家，只输出严格 JSON。"},
                            {"role": "user", "content": prompt},
                        ],
                    },
                )
                resp.raise_for_status()
                raw = resp.json()["choices"][0]["message"]["content"]
                parsed = json.loads(raw)
                for idx, v in enumerate(parsed.get("variants", [])[:multiplier], start=1):
                    new_claim = str(v.get("claim") or "").strip()
                    new_rat = str(v.get("rationale") or row["gold_rationale"]).strip()[:180]
                    if len(new_claim) < 10:
                        continue
                    v_obj = FactCheckVerdict(
                        verdict=row["gold_verdict"],
                        evidence_id=row["gold_evidence_id"],
                        error_type=row["gold_error_type"],
                        rationale=new_rat,
                    )
                    v_json = json.dumps(v_obj.model_dump(), ensure_ascii=False, separators=(",", ":"))
                    # Programmatic rejection check
                    ok_obj, err = parse_verdict_json(v_json)
                    if ok_obj is None or err:
                        continue
                    expanded.append(
                        {
                            **row,
                            "id": f"{row['id']}_distill_{idx}",
                            "claim": new_claim,
                            "gold_rationale": new_rat,
                            "messages": format_chat_messages(
                                brand_name=row["brand_name"],
                                truth_base=row["truth_base"],
                                claim=new_claim,
                                verdict_json=v_json,
                            ),
                        }
                    )
                    added += 1
            except Exception as exc:  # noqa: BLE001
                print(f"[warn] teacher distillation skipped for {row['id']}: {exc}", file=sys.stderr)

    deduped, dstats = deduplicate_samples(expanded, near_dup_threshold=0.88)
    with train_path.open("w", encoding="utf-8") as fh:
        for item in deduped:
            fh.write(json.dumps(item, ensure_ascii=False) + "\n")
    print(f"[distill] added={added}, after_dedup={len(deduped)}, dedup_stats={dstats}")
    return len(deduped)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build anti-leakage fact-checking SFT dataset splits.")
    parser.add_argument("--out-dir", default="data/splits", help="Output directory for JSONL splits")
    parser.add_argument("--version", choices=["v1", "v2", "both"], default="v2", help="Build v1, v2 production hard splits, or both")
    parser.add_argument("--general-replay-ratio", type=float, default=0.15, help="General replay mix ratio in train")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--teacher-base-url", default="", help="Optional OpenAI-compatible Teacher API base URL")
    parser.add_argument("--teacher-api-key", default="", help="Optional Teacher API key")
    parser.add_argument("--teacher-model", default="deepseek-chat")
    parser.add_argument("--paraphrase-multiplier", type=int, default=3)
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    if not out_dir.is_absolute():
        out_dir = ROOT / out_dir

    if args.version in {"v1", "both"}:
        manifest_v1 = build_clean_splits(
            output_dir=out_dir,
            general_replay_ratio=args.general_replay_ratio,
            seed=args.seed,
        )
        print("=== V1 MANIFEST ===")
        print(json.dumps(manifest_v1, ensure_ascii=False, indent=2))

    if args.version in {"v2", "both"}:
        manifest_v2 = build_v2_production_splits(
            output_dir=out_dir,
            general_replay_ratio=args.general_replay_ratio,
            seed=args.seed,
        )
        print("=== V2 PRODUCTION MANIFEST ===")
        print(json.dumps(manifest_v2, ensure_ascii=False, indent=2))

    if args.teacher_base_url and args.teacher_api_key:
        target_train = out_dir / ("train_v2.jsonl" if args.version in {"v2", "both"} else "train.jsonl")
        _distill_paraphrases_for_train(
            train_path=target_train,
            base_url=args.teacher_base_url,
            api_key=args.teacher_api_key,
            model=args.teacher_model,
            multiplier=args.paraphrase_multiplier,
        )


if __name__ == "__main__":
    main()
