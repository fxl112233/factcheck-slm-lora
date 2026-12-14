"""Comprehensive offline CPU tests for v2.0 Production-Grade Post-Training Pipeline."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.data_pipeline import BRAND_CATALOG, GENERAL_REPLAY_TEMPLATES
from factcheck_slm.hard_data import EXTRA_BRAND_CATALOG, build_v2_production_splits
from factcheck_slm.metrics import compute_eval_metrics, render_ablation_markdown


def _run_py(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, *args],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        check=True,
    )


def test_v2_brand_split_zero_leakage_and_five_hard_archetypes(tmp_path: Path) -> None:
    assert len(BRAND_CATALOG) + len(EXTRA_BRAND_CATALOG) == 14
    manifest = build_v2_production_splits(output_dir=tmp_path, seed=42)
    assert manifest["zero_brand_leakage_verified"] is True

    train_b = set(manifest["brand_groups"]["train"])
    val_b = set(manifest["brand_groups"]["val"])
    test_b = set(manifest["brand_groups"]["test"])
    assert len(train_b) == 9
    assert len(val_b) == 2
    assert len(test_b) == 3
    assert train_b.isdisjoint(val_b)
    assert train_b.isdisjoint(test_b)
    assert val_b.isdisjoint(test_b)

    required_cats = {
        "competitor_interleaved",
        "markdown_table",
        "unit_equivalence",
        "compound_multi_claim",
        "adversarial_paraphrase",
    }
    ood_cats = set(manifest["hard_category_distribution"]["test_ood_hard"].keys())
    assert required_cats.issubset(ood_cats)
    assert manifest["counts"]["train_v2_total"] >= 600
    assert manifest["counts"]["test_ood_hard"] >= 60


def test_dpo_mining_on_policy_and_zero_test_leakage(tmp_path: Path) -> None:
    # 1. Run mock eval on train_v2 to generate real-looking mistakes for on-policy mining
    train_eval_json = tmp_path / "train_mock_eval.json"
    _run_py(
        "scripts/02_eval_benchmark.py",
        "--split",
        "data/splits/train_v2.jsonl",
        "--mock-mode",
        "sycophantic_base",
        "--limit",
        "80",
        "--output",
        str(train_eval_json),
    )

    # 2. Mine DPO pairs combining on-policy mistakes + hard-contrastive pairs
    dpo_dir = tmp_path / "dpo"
    _run_py(
        "scripts/03b_mine_dpo_pairs.py",
        "--from-train-eval",
        str(train_eval_json),
        "--out-dir",
        str(dpo_dir),
    )
    manifest = json.loads((dpo_dir / "dpo_manifest.json").read_text(encoding="utf-8"))
    assert manifest["zero_test_brand_leakage_verified"] is True
    assert manifest["train_sources"].get("on_policy_mistake", 0) > 0
    assert manifest["train_sources"].get("hard_contrastive", 0) > 0
    forbidden = set(manifest["forbidden_test_brands"])
    assert forbidden.isdisjoint(set(manifest["train_brands"]))
    assert forbidden.isdisjoint(set(manifest["val_brands"]))

    # 3. Verify anti-leakage guard raises AssertionError if a test brand sneaks into train split
    sys.path.insert(0, str(ROOT / "scripts"))
    import importlib

    miner = importlib.import_module("03b_mine_dpo_pairs")
    leaked_row = {
        "id": "leak_01",
        "sample_type": "factcheck",
        "brand_code": "aurora_lake",
        "messages": [
            {"role": "system", "content": "s"},
            {"role": "user", "content": "u"},
            {"role": "assistant", "content": '{"verdict":"Supported"}'},
        ],
    }
    with pytest.raises(AssertionError, match="ANTI-LEAKAGE"):
        miner.mine_dpo_split(
            [leaked_row],
            forbidden_brands={"aurora_lake"},
            eval_report_path=None,
            include_contrastive=True,
            contrastive_ratio=1.0,
            seed=42,
        )


def test_v2_dry_runs_qlora_dora_dpo_and_awq() -> None:
    _run_py("scripts/03_train_qlora.py", "--config", "configs/v2_qlora_hard.yaml", "--dry-run")
    _run_py("scripts/03_train_qlora.py", "--config", "configs/v2_dora_hard.yaml", "--dry-run")
    _run_py("scripts/03c_train_dpo.py", "--config", "configs/v2_dpo_align.yaml", "--dry-run")
    _run_py("scripts/04b_quantize_awq.py", "--dry-run")


def test_general_retention_eval_disjoint_and_detects_forgetting(tmp_path: Path) -> None:
    sys.path.insert(0, str(ROOT / "scripts"))
    import importlib

    ret_mod = importlib.import_module("02b_eval_general_retention")
    replay_prompts = {str(t[1]).strip() for t in GENERAL_REPLAY_TEMPLATES}
    eval_prompts = {item["prompt"].strip() for item in ret_mod.RETENTION_ITEMS}
    assert len(ret_mod.RETENTION_ITEMS) == 30
    assert replay_prompts.isdisjoint(eval_prompts)

    base_out = tmp_path / "ret_base.json"
    forget_out = tmp_path / "ret_forget.json"
    _run_py("scripts/02b_eval_general_retention.py", "--mock-mode", "baseline", "--output", str(base_out))
    _run_py("scripts/02b_eval_general_retention.py", "--mock-mode", "forgetting", "--output", str(forget_out))

    base_score = json.loads(base_out.read_text(encoding="utf-8"))["summary"]["general_retention_score"]
    forget_score = json.loads(forget_out.read_text(encoding="utf-8"))["summary"]["general_retention_score"]
    assert base_score == 100.0
    assert forget_score < 25.0


def test_ood_eval_and_multi_stage_ablation_report(tmp_path: Path) -> None:
    base_json = tmp_path / "ood_base.json"
    sft_json = tmp_path / "ood_sft.json"
    out_md = tmp_path / "ablation.md"

    _run_py(
        "scripts/02_eval_benchmark.py",
        "--split",
        "data/splits/test_ood_hard.jsonl",
        "--mock-mode",
        "sycophantic_base",
        "--output",
        str(base_json),
    )
    _run_py(
        "scripts/02_eval_benchmark.py",
        "--split",
        "data/splits/test_ood_hard.jsonl",
        "--mock-mode",
        "aligned_sft",
        "--output",
        str(sft_json),
    )
    _run_py(
        "scripts/07_compare_reports.py",
        "--title",
        "Test OOD Ablation",
        "--reports",
        f"Base-7B:{base_json}",
        f"v2-SFT+DPO:{sft_json}",
        "--out",
        str(out_md),
    )

    md_text = out_md.read_text(encoding="utf-8")
    assert "Test OOD Ablation" in md_text
    assert "Per-Hard-Category Accuracy" in md_text
    assert "competitor_interleaved" in md_text
    assert "markdown_table" in md_text
    assert "unit_equivalence" in md_text

    # Direct unit check of per_hard_category in compute_eval_metrics
    base_report = json.loads(base_json.read_text(encoding="utf-8"))
    recomputed = compute_eval_metrics(base_report["predictions"])
    assert "markdown_table" in recomputed["per_hard_category"]
    rendered = render_ablation_markdown([("Base", recomputed)])
    assert "markdown_table" in rendered
