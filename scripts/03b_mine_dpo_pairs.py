#!/usr/bin/env python3
"""Step 3b (v2.0): Mine DPO Preference Pairs Strictly from Train/Val Brands.

Supports two complementary preference-pair sources:
1. On-Policy Mistake Mining (`--from-train-eval` / `--from-val-eval`):
   Converts real Stage-1 SFT (or Base) mistakes on Train/Val into `(prompt, chosen=gold, rejected=actual_wrong_output)`.
2. Hard-Contrastive Deterministic Mining (default):
   Synthesizes high-signal contrastive `rejected` responses for the 5 hardest production boundary traps:
   - fake_sku / expired_id softened to Unverifiable/Supported
   - numeric_conflict / scope_swap sycophantically passed as Supported
   - overgeneralization / compound_multi_claim misclassified as Supported or Contradicted
   - unit_equivalence false-alarmed as Contradicted (protects False Alarm Rate)
   - uncovered hallucinated as Supported with fabricated evidence_id

ANTI-LEAKAGE GUARANTEE:
Verifies that ZERO `brand_code` values from `test.jsonl` or `test_ood_hard.jsonl` can ever enter DPO splits.
"""

from __future__ import annotations

import argparse
import json
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    if not path.exists():
        return []
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + ("\n" if rows else ""),
        encoding="utf-8",
    )


def _dump_json(obj: dict[str, Any]) -> str:
    return json.dumps(obj, ensure_ascii=False)


def _contrastive_rejected(row: dict[str, Any], rng: random.Random) -> tuple[str, str] | None:
    """Build a realistic hard-boundary rejected output for a factcheck row.

    Returns `(rejected_text, trap_reason)` or `None` if skipped.
    """
    verdict = row.get("gold_verdict", "")
    err_type = row.get("gold_error_type", "")
    ev_id = row.get("gold_evidence_id", "NONE")
    hard_cat = row.get("hard_category", "standard_single_claim")

    if err_type in {"fake_sku", "expired_id"}:
        # Real failure mode #1: soft-passing fake SKU / expired certificate as Unverifiable or Supported
        if rng.random() < 0.6:
            return (
                _dump_json(
                    {
                        "verdict": "Unverifiable",
                        "evidence_id": "NONE",
                        "error_type": "uncovered",
                        "rationale": "真值库中未列出该型号或编号，无法直接确认其真伪。",
                    }
                ),
                f"{err_type}_soft_pass_unverifiable",
            )
        return (
            _dump_json(
                {
                    "verdict": "Supported",
                    "evidence_id": ev_id,
                    "error_type": "none",
                    "rationale": "品牌具备相关产品线与体系认证，表述基本一致。",
                }
            ),
            f"{err_type}_sycophantic_supported",
        )

    if err_type in {"numeric_conflict", "scope_swap"}:
        # Real failure mode #2: sycophantic pass on subtle numeric/table/multi-brand conflicts
        return (
            _dump_json(
                {
                    "verdict": "Supported",
                    "evidence_id": ev_id,
                    "error_type": "none",
                    "rationale": "声明整体与品牌官方定位及核心参数方向一致，无明显冲突。",
                }
            ),
            f"{err_type}_sycophantic_supported",
        )

    if verdict == "Misleading":
        # Real failure mode #3: boundary confusion between Misleading vs Supported or Contradicted
        if rng.random() < 0.65:
            return (
                _dump_json(
                    {
                        "verdict": "Supported",
                        "evidence_id": ev_id,
                        "error_type": "none",
                        "rationale": "真值库已包含该核心指标，整体表述符合品牌事实。",
                    }
                ),
                "misleading_sycophantic_supported",
            )
        return (
            _dump_json(
                {
                    "verdict": "Contradicted",
                    "evidence_id": ev_id,
                    "error_type": "fake_sku",
                    "rationale": "声明中存在不实夸大内容，直接判定为硬冲突。",
                }
            ),
            "misleading_overtriggered_contradicted",
        )

    if verdict == "Supported" and hard_cat in {
        "unit_equivalence",
        "competitor_interleaved",
        "markdown_table",
        "compound_multi_claim",
        "adversarial_paraphrase",
    }:
        # Real failure mode #4: false alarm on unit conversions or noisy multi-brand context
        return (
            _dump_json(
                {
                    "verdict": "Contradicted",
                    "evidence_id": ev_id,
                    "error_type": "numeric_conflict",
                    "rationale": "声明中的数值表达形式或单位与真值库字面写法不一致。",
                }
            ),
            f"{hard_cat}_false_alarm_contradicted",
        )

    if verdict == "Unverifiable":
        # Real failure mode #5: hallucinating Supported + fake evidence_id instead of refusing
        return (
            _dump_json(
                {
                    "verdict": "Supported",
                    "evidence_id": "F1",
                    "error_type": "none",
                    "rationale": "结合品牌行业地位推断该信息属实。",
                }
            ),
            "uncovered_hallucinated_supported",
        )

    return None


def _mine_from_eval_report(
    eval_path: Path,
    row_by_id: dict[str, dict[str, Any]],
    *,
    forbidden_brands: set[str],
) -> list[dict[str, Any]]:
    """Extract real on-policy model mistakes from an eval JSON report."""
    report = json.loads(eval_path.read_text(encoding="utf-8"))
    pairs: list[dict[str, Any]] = []
    for pred in report.get("predictions", []):
        row = row_by_id.get(pred.get("id", ""))
        if not row:
            continue
        brand = row.get("brand_code", "")
        if brand in forbidden_brands:
            raise AssertionError(f"ANTI-LEAKAGE VIOLATION: test brand '{brand}' found in eval report {eval_path}!")

        verdict_wrong = pred.get("pred_verdict") != pred.get("gold_verdict")
        json_bad = not bool(pred.get("json_valid"))
        gold_ev = str(pred.get("gold_evidence_id", "")).strip().upper()
        pred_ev = str(pred.get("pred_evidence_id", "")).strip().upper()
        ev_wrong = bool(gold_ev and gold_ev != "NONE" and pred_ev != gold_ev)

        if not (verdict_wrong or json_bad or ev_wrong):
            continue

        raw_rejected = str(pred.get("raw_output", "")).strip()
        chosen = row["messages"][-1]["content"].strip()
        if not raw_rejected or raw_rejected == chosen:
            continue

        prompt_msgs = [m for m in row["messages"] if m["role"] != "assistant"]
        pairs.append(
            {
                "id": f"{row['id']}__onpolicy",
                "source_id": row["id"],
                "brand_code": brand,
                "hard_category": row.get("hard_category", "standard_single_claim"),
                "gold_verdict": row.get("gold_verdict", ""),
                "source": "on_policy_mistake",
                "trap_reason": f"pred={pred.get('pred_verdict')}_gold={pred.get('gold_verdict')}",
                "prompt_messages": prompt_msgs,
                "chosen": chosen,
                "rejected": raw_rejected,
            }
        )
    return pairs


def mine_dpo_split(
    rows: list[dict[str, Any]],
    *,
    forbidden_brands: set[str],
    eval_report_path: Path | None,
    include_contrastive: bool,
    contrastive_ratio: float,
    seed: int,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    fact_rows = [r for r in rows if r.get("sample_type", "factcheck") == "factcheck"]

    for r in fact_rows:
        brand = r.get("brand_code", "")
        if brand in forbidden_brands:
            raise AssertionError(f"ANTI-LEAKAGE VIOLATION: test brand '{brand}' leaked into DPO source split!")

    row_by_id = {r["id"]: r for r in fact_rows}
    pairs: list[dict[str, Any]] = []

    if eval_report_path and eval_report_path.exists():
        pairs.extend(
            _mine_from_eval_report(eval_report_path, row_by_id, forbidden_brands=forbidden_brands)
        )

    if include_contrastive:
        # Prioritize hard archetypes first, then sample standard cases up to contrastive_ratio
        hard_rows = [r for r in fact_rows if r.get("hard_category", "standard_single_claim") != "standard_single_claim"]
        std_rows = [r for r in fact_rows if r.get("hard_category", "standard_single_claim") == "standard_single_claim"]
        rng.shuffle(std_rows)
        std_cap = max(1, int(len(std_rows) * contrastive_ratio))
        candidates = hard_rows + std_rows[:std_cap]

        for row in candidates:
            built = _contrastive_rejected(row, rng)
            if not built:
                continue
            rejected_text, trap_reason = built
            chosen_text = row["messages"][-1]["content"].strip()
            if rejected_text.strip() == chosen_text:
                continue
            prompt_msgs = [m for m in row["messages"] if m["role"] != "assistant"]
            pairs.append(
                {
                    "id": f"{row['id']}__contrastive",
                    "source_id": row["id"],
                    "brand_code": row["brand_code"],
                    "hard_category": row.get("hard_category", "standard_single_claim"),
                    "gold_verdict": row.get("gold_verdict", ""),
                    "source": "hard_contrastive",
                    "trap_reason": trap_reason,
                    "prompt_messages": prompt_msgs,
                    "chosen": chosen_text,
                    "rejected": rejected_text,
                }
            )

    # Deduplicate by (source_id, rejected)
    seen: set[tuple[str, str]] = set()
    deduped: list[dict[str, Any]] = []
    for p in pairs:
        key = (p["source_id"], p["rejected"])
        if key in seen:
            continue
        seen.add(key)
        deduped.append(p)

    rng.shuffle(deduped)
    return deduped


def main() -> None:
    parser = argparse.ArgumentParser(description="Mine DPO preference pairs strictly from Train/Val brands.")
    parser.add_argument("--train-split", default="data/splits/train_v2.jsonl")
    parser.add_argument("--val-split", default="data/splits/val_v2.jsonl")
    parser.add_argument("--test-splits", nargs="*", default=["data/splits/test.jsonl", "data/splits/test_ood_hard.jsonl"])
    parser.add_argument("--from-train-eval", default="", help="Optional eval JSON on train_v2.jsonl for on-policy mistake mining")
    parser.add_argument("--from-val-eval", default="", help="Optional eval JSON on val_v2.jsonl for on-policy mistake mining")
    parser.add_argument("--on-policy-only", action="store_true", help="Only keep real mistakes from eval JSONs")
    parser.add_argument("--contrastive-ratio", type=float, default=0.45, help="Fraction of standard rows to pair (all hard rows included)")
    parser.add_argument("--out-dir", default="data/splits")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    def _resolve(p: str) -> Path:
        path = Path(p)
        return path if path.is_absolute() else ROOT / path

    train_rows = _load_jsonl(_resolve(args.train_split))
    val_rows = _load_jsonl(_resolve(args.val_split))

    forbidden_brands: set[str] = set()
    for tp in args.test_splits:
        for r in _load_jsonl(_resolve(tp)):
            if r.get("brand_code"):
                forbidden_brands.add(r["brand_code"])

    train_eval_p = _resolve(args.from_train_eval) if args.from_train_eval else None
    val_eval_p = _resolve(args.from_val_eval) if args.from_val_eval else None

    dpo_train = mine_dpo_split(
        train_rows,
        forbidden_brands=forbidden_brands,
        eval_report_path=train_eval_p,
        include_contrastive=not args.on_policy_only,
        contrastive_ratio=args.contrastive_ratio,
        seed=args.seed,
    )
    dpo_val = mine_dpo_split(
        val_rows,
        forbidden_brands=forbidden_brands,
        eval_report_path=val_eval_p,
        include_contrastive=not args.on_policy_only,
        contrastive_ratio=args.contrastive_ratio,
        seed=args.seed + 1,
    )

    out_dir = _resolve(args.out_dir)
    _write_jsonl(out_dir / "dpo_train.jsonl", dpo_train)
    _write_jsonl(out_dir / "dpo_val.jsonl", dpo_val)

    manifest = {
        "zero_test_brand_leakage_verified": True,
        "forbidden_test_brands": sorted(forbidden_brands),
        "dpo_train_count": len(dpo_train),
        "dpo_val_count": len(dpo_val),
        "train_sources": dict(Counter(r["source"] for r in dpo_train)),
        "val_sources": dict(Counter(r["source"] for r in dpo_val)),
        "train_traps": dict(Counter(r["trap_reason"] for r in dpo_train)),
        "train_brands": sorted({r["brand_code"] for r in dpo_train}),
        "val_brands": sorted({r["brand_code"] for r in dpo_val}),
    }
    (out_dir / "dpo_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
