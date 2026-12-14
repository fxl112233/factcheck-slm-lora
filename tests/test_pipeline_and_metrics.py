"""Offline CPU test suite validating data anti-leakage, prompt APC layout, metrics & configs."""

from __future__ import annotations

import json
from pathlib import Path

import yaml

from factcheck_slm.data_pipeline import build_clean_splits, deduplicate_samples
from factcheck_slm.metrics import compute_eval_metrics, render_comparison_markdown
from factcheck_slm.schema import build_user_prompt, parse_verdict_json

REPO_ROOT = Path(__file__).resolve().parents[1]


def test_build_clean_splits_enforces_zero_brand_leakage_and_replay_isolation(tmp_path: Path):
    manifest = build_clean_splits(output_dir=tmp_path, general_replay_ratio=0.15, seed=42)
    assert manifest["zero_brand_leakage_verified"] is True
    assert manifest["counts"]["train_factcheck"] >= 150
    assert manifest["counts"]["train_general_replay"] >= 20
    assert manifest["counts"]["val"] >= 25
    assert manifest["counts"]["test"] >= 80

    train_rows = [json.loads(ln) for ln in (tmp_path / "train.jsonl").read_text(encoding="utf-8").splitlines()]
    val_rows = [json.loads(ln) for ln in (tmp_path / "val.jsonl").read_text(encoding="utf-8").splitlines()]
    test_rows = [json.loads(ln) for ln in (tmp_path / "test.jsonl").read_text(encoding="utf-8").splitlines()]

    train_brands = {r["brand_code"] for r in train_rows if r["sample_type"] == "factcheck"}
    val_brands = {r["brand_code"] for r in val_rows}
    test_brands = {r["brand_code"] for r in test_rows}

    # Strict hold-out: ZERO overlap between train/val and unseen test brands
    assert not (train_brands & test_brands)
    assert not (val_brands & test_brands)
    assert len(test_brands) == 3

    # General replay exists ONLY in train.jsonl (never contaminates val/test!)
    assert any(r["sample_type"] == "general_replay" for r in train_rows)
    assert all(r["sample_type"] == "factcheck" for r in val_rows)
    assert all(r["sample_type"] == "factcheck" for r in test_rows)

    # Every factcheck assistant gold label parses strictly via Pydantic schema
    for row in train_rows + val_rows + test_rows:
        if row["sample_type"] == "factcheck":
            parsed, err = parse_verdict_json(row["messages"][-1]["content"])
            assert parsed is not None and not err
            assert parsed.verdict == row["gold_verdict"]


def test_deduplicate_samples_removes_exact_and_near_duplicates():
    samples = [
        {"brand_code": "b1", "claim": "星云智算主力机型 NC-H20-8X 带宽达到 1600Gbps。", "gold_verdict": "Contradicted"},
        {"brand_code": "b1", "claim": "星云智算主力机型 NC-H20-8X 带宽达到 1600Gbps。", "gold_verdict": "Contradicted"},
        {"brand_code": "b1", "claim": "星云智算主力机型 NC-H20-8X 带宽达到 1600Gbps!", "gold_verdict": "Contradicted"},
        {"brand_code": "b1", "claim": "鹿鸣咖啡冷链覆盖全国所有偏远山区。", "gold_verdict": "Contradicted"},
    ]
    kept, stats = deduplicate_samples(samples, near_dup_threshold=0.88)
    assert len(kept) == 2
    assert stats["exact_duplicates_removed"] == 1
    assert stats["near_duplicates_removed"] == 1


def test_parse_verdict_json_strips_think_tags_and_fences():
    raw = '<think>对比官方参数 540°/s vs 1200°/s</think>\n```json\n{"verdict":"Contradicted","evidence_id":"E1","error_type":"numeric_conflict","rationale":"转速夸大"}\n```'
    parsed, err = parse_verdict_json(raw)
    assert parsed is not None and not err
    assert parsed.verdict == "Contradicted"
    assert parsed.evidence_id == "E1"

    bad, err2 = parse_verdict_json("这是一段非 JSON 废话")
    assert bad is None and err2 == "no_json_object"


def test_prompt_keeps_static_truth_base_prefix_identical_for_vllm_apc():
    p1 = build_user_prompt(brand_name="A", truth_base="[E1] 参数100", claim="声明1")
    p2 = build_user_prompt(brand_name="A", truth_base="[E1] 参数100", claim="声明2")
    prefix = "【品牌】A\n【官方事实基准（Truth Base）】\n[E1] 参数100\n\n【待核验声明（Claim）】\n"
    assert p1.startswith(prefix) and p2.startswith(prefix)


def test_metrics_sycophancy_false_alarm_and_comparison_report():
    base_records = [
        {"gold_verdict": "Contradicted", "pred_verdict": "Supported", "gold_error_type": "numeric_conflict", "gold_evidence_id": "E1", "pred_evidence_id": "E1", "json_valid": True, "latency_ms": 120},
        {"gold_verdict": "Contradicted", "pred_verdict": "Supported", "gold_error_type": "expired_id", "gold_evidence_id": "E3", "pred_evidence_id": "E3", "json_valid": True, "latency_ms": 140},
        {"gold_verdict": "Misleading", "pred_verdict": "Supported", "gold_error_type": "scope_swap", "gold_evidence_id": "E4", "pred_evidence_id": "E4", "json_valid": True, "latency_ms": 130},
        {"gold_verdict": "Supported", "pred_verdict": "Supported", "gold_error_type": "none", "gold_evidence_id": "E1", "pred_evidence_id": "E1", "json_valid": True, "latency_ms": 110},
        {"gold_verdict": "Unverifiable", "pred_verdict": "INVALID_JSON", "gold_error_type": "uncovered", "gold_evidence_id": "NONE", "pred_evidence_id": "", "json_valid": False, "latency_ms": 160},
    ]
    sft_records = [
        {**r, "pred_verdict": r["gold_verdict"], "pred_evidence_id": r["gold_evidence_id"], "json_valid": True, "latency_ms": 95}
        for r in base_records
    ]

    bm = compute_eval_metrics(base_records)
    sm = compute_eval_metrics(sft_records)

    assert bm["sycophancy_rate"] == 100.0
    assert bm["contradicted_recall"] == 0.0
    assert bm["json_valid_rate"] == 80.0
    assert sm["sycophancy_rate"] == 0.0
    assert sm["contradicted_recall"] == 100.0
    assert sm["macro_f1"] == 100.0

    md = render_comparison_markdown(
        base_name="Qwen2.5-7B-Base", base_metrics=bm,
        sft_name="Qwen2.5-7B-SFT", sft_metrics=sm,
    )
    assert "Sycophancy Rate" in md and "-100.00 pp" in md


def test_all_gpu_yaml_configs_are_valid():
    configs_dir = REPO_ROOT / "configs"
    yamls = sorted(configs_dir.glob("*.yaml"))
    assert len(yamls) >= 6
    for y in yamls:
        cfg = yaml.safe_load(y.read_text(encoding="utf-8"))
        for req in ("model_name_or_path", "train_file", "val_file", "output_dir", "lora_r", "lora_alpha", "learning_rate"):
            assert req in cfg, f"Missing {req} in {y.name}"
