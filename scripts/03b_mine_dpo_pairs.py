#!/usr/bin/env python3
"""Mine train/validation preferences from Best-of-N sampling, reports, or hard contrastive examples."""

from __future__ import annotations

import argparse
import asyncio
import json
import random
import sys
from collections import Counter
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


from factcheck_slm.chat import complete_batch, positive_int
from factcheck_slm.schema import parse_verdict_json

TEST_SPLITS = ("test.jsonl", "test_ood_hard.jsonl", "test_v25_antishortcut.jsonl")
HELD_OUT = {"aurora_lake", "axis_forge", "dew_craft", "helix_robotics", "solaris_grid"}


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + ("\n" if rows else ""),
        encoding="utf-8",
    )


def _dump_json(obj: Any) -> str:
    if isinstance(obj, dict):
        keys = ("verdict", "evidence_id", "error_type", "rationale")
        obj = {k: obj[k] for k in (*keys, *sorted(obj.keys() - set(keys))) if k in obj}
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=False)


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


def _canonical(text: str) -> str:
    try:
        return _dump_json(json.loads(text))
    except json.JSONDecodeError:
        return text.strip()


def _pair(row: dict[str, Any], rejected: str, reason: str, source: str) -> dict[str, Any] | None:
    chosen = _canonical(row["messages"][-1]["content"])
    rejected = _canonical(rejected)
    if not rejected or chosen == rejected:
        return None
    suffix = "onpolicy" if source == "on_policy_mistake" else "contrastive"
    return {
        "id": f"{row['id']}__{suffix}",
        "source_id": row["id"],
        "brand_code": row["brand_code"],
        "hard_category": row.get("hard_category", "standard_single_claim"),
        "gold_verdict": row["gold_verdict"],
        "source": source,
        "trap_reason": reason,
        "prompt_messages": row["messages"][:-1],
        "chosen": chosen,
        "rejected": rejected,
    }


def _best_mistake(row: dict[str, Any], texts: list[str]) -> dict[str, Any] | None:
    """Prefer a valid wrong verdict, then citation/type errors, then malformed output."""
    candidates = []
    for raw in texts:
        if not raw.strip():
            continue
        pred, _ = parse_verdict_json(raw)
        if pred is None:
            rank, reason = 0, "invalid_json"
        elif pred.verdict != row["gold_verdict"]:
            rank, reason = 3, f"pred={pred.verdict}_gold={row['gold_verdict']}"
        elif pred.evidence_id.strip().upper() != row["gold_evidence_id"].strip().upper():
            rank, reason = 2, "wrong_evidence"
        elif pred.error_type != row["gold_error_type"]:
            rank, reason = 1, "wrong_error_type"
        else:
            continue
        pair = _pair(row, raw, reason, "on_policy_mistake")
        if pair:
            candidates.append((rank, pair))
    return max(candidates, key=lambda entry: entry[0])[1] if candidates else None


def _mine_from_eval_report(
    eval_path: Path,
    row_by_id: dict[str, dict[str, Any]],
    *,
    forbidden_brands: set[str],
    strict: bool = False,
) -> list[dict[str, Any]]:
    report = json.loads(eval_path.read_text(encoding="utf-8"))
    if strict and (report.get("claim_only") or str(report.get("model", "")).startswith("mock:")):
        raise ValueError("Strict on-policy mining requires real predictions on the original prompts.")
    pairs = []
    for pred in report.get("predictions", []):
        if pred.get("brand_code") in forbidden_brands:
            raise AssertionError(f"ANTI-LEAKAGE VIOLATION: test brand in {eval_path}")
        row = row_by_id.get(pred.get("id"))
        if not row:
            continue
        if row["brand_code"] in forbidden_brands or pred.get("brand_code", row["brand_code"]) != row["brand_code"]:
            raise AssertionError(f"ANTI-LEAKAGE VIOLATION: invalid brand for {row['id']}")
        pair = _best_mistake(row, [pred.get("raw_output") or ""])
        if pair:
            pairs.append(pair)
    return pairs


def mine_dpo_split(
    rows: list[dict[str, Any]],
    *,
    forbidden_brands: set[str],
    eval_report_path: Path | None,
    include_contrastive: bool,
    contrastive_ratio: float,
    seed: int,
    sampling: argparse.Namespace | None = None,
    strict: bool = False,
) -> list[dict[str, Any]]:
    rng = random.Random(seed)
    fact_rows = [r for r in rows if r.get("sample_type", "factcheck") == "factcheck"]

    forbidden_brands = forbidden_brands | HELD_OUT
    for r in fact_rows:
        brand = r.get("brand_code", "")
        if brand in forbidden_brands:
            raise AssertionError(f"ANTI-LEAKAGE VIOLATION: test brand '{brand}' leaked into DPO source split!")

    row_by_id = {r["id"]: r for r in fact_rows}
    pairs: list[dict[str, Any]] = []

    if eval_report_path:
        pairs.extend(_mine_from_eval_report(eval_report_path, row_by_id, forbidden_brands=forbidden_brands, strict=strict))

    if sampling:
        responses = asyncio.run(complete_batch(
            [row["messages"][:-1] for row in fact_rows], base_url=sampling.sample_base_url,
            api_key=sampling.api_key, model=sampling.sample_model, temperature=sampling.temperature,
            max_tokens=sampling.max_tokens, timeout=sampling.timeout, concurrency=sampling.concurrency,
            extra_body_json=sampling.extra_body_json, samples=sampling.samples_per_row,
        ))
        for row, response in zip(fact_rows, responses, strict=True):
            if response.error:
                raise RuntimeError(f"Sampling failed for {row['id']}: {response.error}")
            pair = _best_mistake(row, response.texts)
            if pair:
                pairs.append(pair)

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
            pair = _pair(row, *built, "hard_contrastive")
            if pair:
                pairs.append(pair)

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
    parser.add_argument("--train-split", default="data/splits/train_v25.jsonl")
    parser.add_argument("--val-split", default="data/splits/val_v25.jsonl")
    parser.add_argument("--test-splits", nargs="*", default=[], help="Additional holdouts to exclude")
    parser.add_argument("--from-train-eval", default="")
    parser.add_argument("--from-val-eval", default="")
    parser.add_argument("--sample-base-url", default="")
    parser.add_argument("--sample-model", default="")
    parser.add_argument("--api-key", default="EMPTY")
    parser.add_argument("--samples-per-row", type=positive_int, default=6)
    parser.add_argument("--temperature", type=float, default=0.7)
    parser.add_argument("--concurrency", type=positive_int, default=8)
    parser.add_argument("--timeout", type=float, default=120.0)
    parser.add_argument("--max-tokens", type=positive_int, default=256)
    parser.add_argument("--extra-body-json", default="")
    parser.add_argument("--on-policy-only", action="store_true")
    parser.add_argument("--strict-on-policy", action="store_true")
    parser.add_argument("--allow-contrastive", action="store_true", help="Explicitly mix in synthetic pairs")
    parser.add_argument("--sft-mistakes-out", default="", help="Matching gold SFT rows for the training pairs")
    parser.add_argument("--contrastive-ratio", type=float, default=0.45, help="Fraction of standard rows to pair (all hard rows included)")
    parser.add_argument("--out-dir", default="data/splits")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    if args.sample_base_url and not args.sample_model:
        parser.error("--sample-model is required with --sample-base-url")
    if args.strict_on_policy and not (args.sample_base_url or args.from_train_eval or args.from_val_eval):
        parser.error("--strict-on-policy requires sampling or an evaluation report")

    train_eval = ROOT / args.from_train_eval if args.from_train_eval else None
    val_eval = ROOT / args.from_val_eval if args.from_val_eval else None
    # Older callers supplied only the v2 evaluation report. Infer only known v2 splits.
    if not args.sample_base_url and args.train_split == "data/splits/train_v25.jsonl" and args.val_split == "data/splits/val_v25.jsonl":
        for path in (train_eval, val_eval):
            if path and Path(json.loads(path.read_text(encoding="utf-8")).get("split", "")).name in {"train_v2.jsonl", "val_v2.jsonl"}:
                args.train_split, args.val_split = "data/splits/train_v2.jsonl", "data/splits/val_v2.jsonl"
                break

    forbidden_brands = set(HELD_OUT)
    for path in [*(ROOT / "data/splits" / name for name in TEST_SPLITS), *(ROOT / p for p in args.test_splits)]:
        forbidden_brands.update(r["brand_code"] for r in _load_jsonl(path) if r.get("brand_code"))

    train_rows = _load_jsonl(ROOT / args.train_split)
    val_rows = _load_jsonl(ROOT / args.val_split)
    include_contrastive = args.allow_contrastive or not (
        args.on_policy_only or args.strict_on_policy or args.sample_base_url
    )
    options = dict(
        forbidden_brands=forbidden_brands,
        include_contrastive=include_contrastive,
        contrastive_ratio=args.contrastive_ratio,
        sampling=args if args.sample_base_url else None,
        strict=args.strict_on_policy,
    )
    dpo_train = mine_dpo_split(train_rows, eval_report_path=train_eval, seed=args.seed, **options)
    dpo_val = mine_dpo_split(val_rows, eval_report_path=val_eval, seed=args.seed + 1, **options)

    out_dir = ROOT / args.out_dir
    legacy = Path(args.train_split).name == "train_v2.jsonl"
    suffix = "" if legacy else "_v25"
    _write_jsonl(out_dir / f"dpo_train{suffix}.jsonl", dpo_train)
    _write_jsonl(out_dir / f"dpo_val{suffix}.jsonl", dpo_val)
    if args.sft_mistakes_out:
        sft_rows = [
            {
                "id": pair["id"],
                "source_id": pair["source_id"],
                "brand_code": pair["brand_code"],
                "messages": [*pair["prompt_messages"], {"role": "assistant", "content": pair["chosen"]}],
            }
            for pair in dpo_train
        ]
        _write_jsonl(ROOT / args.sft_mistakes_out, sft_rows)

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
    (out_dir / f"dpo_manifest{suffix}.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
