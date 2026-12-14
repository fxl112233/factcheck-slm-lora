"""Deterministic Evaluation Metrics for Anti-Sycophancy Brand Fact-Checking SLMs.

Measures not only Macro-F1 and strict JSON validity, but the two production metrics that
make or break small-model fact-checking judges:
- `sycophancy_rate`: fraction of true `Contradicted` + `Misleading` samples erroneously
  passed as `Supported` (the core failure mode of off-the-shelf 7B models).
- `false_alarm_rate`: fraction of `Supported` + `Unverifiable` samples erroneously
  flagged as `Contradicted` (prevents customer alert fatigue).
"""

from __future__ import annotations

import math
from typing import Any, Sequence

from factcheck_slm.schema import VALID_VERDICTS


def percentile(values: Sequence[float], pct: float) -> float:
    if not values:
        return 0.0
    ordered = sorted(float(v) for v in values)
    if len(ordered) == 1:
        return round(ordered[0], 2)
    rank = (max(0.0, min(100.0, pct)) / 100.0) * (len(ordered) - 1)
    lo = int(math.floor(rank))
    hi = int(math.ceil(rank))
    if lo == hi:
        return round(ordered[lo], 2)
    w = rank - lo
    return round(ordered[lo] * (1.0 - w) + ordered[hi] * w, 2)


def compute_eval_metrics(records: Sequence[dict[str, Any]]) -> dict[str, Any]:
    """Compute per-class P/R/F1, Macro-F1, Sycophancy Rate, False-Alarm Rate & Exact-ID trap accuracy."""
    total = len(records)
    if total == 0:
        return {"total_samples": 0, "json_valid_rate": 0.0, "macro_f1": 0.0}

    json_valid = sum(1 for r in records if r.get("json_valid"))
    exact_matches = sum(1 for r in records if r.get("pred_verdict") == r.get("gold_verdict"))
    latencies = [float(r.get("latency_ms", 0.0)) for r in records if r.get("latency_ms") is not None]

    per_class: dict[str, dict[str, Any]] = {}
    f1_list: list[float] = []

    for label in VALID_VERDICTS:
        tp = sum(1 for r in records if r.get("gold_verdict") == label and r.get("pred_verdict") == label)
        fp = sum(1 for r in records if r.get("gold_verdict") != label and r.get("pred_verdict") == label)
        fn = sum(1 for r in records if r.get("gold_verdict") == label and r.get("pred_verdict") != label)
        support = tp + fn
        prec = tp / (tp + fp) if (tp + fp) > 0 else 0.0
        rec = tp / (tp + fn) if (tp + fn) > 0 else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) > 0 else 0.0
        per_class[label] = {
            "support": support,
            "tp": tp,
            "fp": fp,
            "fn": fn,
            "precision": round(prec * 100.0, 2),
            "recall": round(rec * 100.0, 2),
            "f1": round(f1 * 100.0, 2),
        }
        if support > 0:
            f1_list.append(f1)

    # Anti-sycophancy KPI: true error samples (Contradicted / Misleading) falsely approved as Supported
    true_errors = [r for r in records if r.get("gold_verdict") in {"Contradicted", "Misleading"}]
    sycophancy_hits = sum(1 for r in true_errors if r.get("pred_verdict") == "Supported")
    sycophancy_rate = round(100.0 * sycophancy_hits / len(true_errors), 2) if true_errors else 0.0

    # High-risk conflict recall (Contradicted + Misleading caught as either Contradicted or Misleading)
    conflict_caught = sum(
        1 for r in true_errors if r.get("pred_verdict") in {"Contradicted", "Misleading"}
    )
    conflict_detection_recall = (
        round(100.0 * conflict_caught / len(true_errors), 2) if true_errors else 0.0
    )

    # False alarm KPI: safe samples (Supported / Unverifiable) falsely flagged as Contradicted
    non_contradicted = [r for r in records if r.get("gold_verdict") in {"Supported", "Unverifiable"}]
    false_alarms = sum(1 for r in non_contradicted if r.get("pred_verdict") == "Contradicted")
    false_alarm_rate = (
        round(100.0 * false_alarms / len(non_contradicted), 2) if non_contradicted else 0.0
    )

    # Exact-ID trap accuracy (expired certificates, fake SKUs, near-miss IDs)
    id_traps = [r for r in records if r.get("gold_error_type") in {"expired_id", "fake_sku"}]
    id_trap_ok = sum(1 for r in id_traps if r.get("pred_verdict") == r.get("gold_verdict"))
    exact_id_trap_acc = round(100.0 * id_trap_ok / len(id_traps), 2) if id_traps else 0.0

    # Evidence ID citation accuracy on non-Unverifiable samples
    cited_samples = [r for r in records if r.get("gold_evidence_id") and r.get("gold_evidence_id") != "NONE"]
    cited_ok = sum(
        1
        for r in cited_samples
        if str(r.get("pred_evidence_id", "")).strip().upper() == str(r.get("gold_evidence_id", "")).strip().upper()
    )
    evidence_id_acc = round(100.0 * cited_ok / len(cited_samples), 2) if cited_samples else 0.0

    return {
        "total_samples": total,
        "json_valid_rate": round(100.0 * json_valid / total, 2),
        "accuracy": round(100.0 * exact_matches / total, 2),
        "macro_f1": round(100.0 * (sum(f1_list) / len(f1_list)), 2) if f1_list else 0.0,
        "contradicted_recall": per_class["Contradicted"]["recall"],
        "conflict_detection_recall": conflict_detection_recall,
        "sycophancy_rate": sycophancy_rate,
        "false_alarm_rate": false_alarm_rate,
        "exact_id_trap_accuracy": exact_id_trap_acc,
        "evidence_id_accuracy": evidence_id_acc,
        "p50_latency_ms": percentile(latencies, 50),
        "p95_latency_ms": percentile(latencies, 95),
        "per_class": per_class,
    }


def render_comparison_markdown(
    *,
    base_name: str,
    base_metrics: dict[str, Any],
    sft_name: str,
    sft_metrics: dict[str, Any],
) -> str:
    """Render a side-by-side Base vs SFT evaluation report for README & resume evidence."""
    rows = [
        ("JSON 严格合法率 (%)", "json_valid_rate", True),
        ("4 分类总体准确率 (%)", "accuracy", True),
        ("Macro-F1 (%)", "macro_f1", True),
        ("高危冲突召回率 Contradicted Recall (%)", "contradicted_recall", True),
        ("综合幻觉检出率 Conflict+Misleading (%)", "conflict_detection_recall", True),
        ("老好人误放行率 Sycophancy Rate (%, ↓越低越好)", "sycophancy_rate", False),
        ("误报率 False Alarm Rate (%, ↓越低越好)", "false_alarm_rate", False),
        ("精确编号/过期证书陷阱准确率 (%)", "exact_id_trap_accuracy", True),
        ("证据编号溯源准确率 (%)", "evidence_id_accuracy", True),
        ("P50 / P95 单条延迟 (ms)", None, None),
    ]
    lines = [
        f"# Base vs QLoRA SFT Evaluation Report",
        "",
        f"- **Base Model**: `{base_name}` (N={base_metrics.get('total_samples', 0)})",
        f"- **Fine-Tuned Model**: `{sft_name}` (N={sft_metrics.get('total_samples', 0)})",
        "",
        "| 评测指标 | Base 模型 | SFT 微调模型 | 变化 (Delta) |",
        "|---|---:|---:|---:|",
    ]
    for label, key, higher_better in rows:
        if key is None:
            b_lat = f"{base_metrics.get('p50_latency_ms', 0)} / {base_metrics.get('p95_latency_ms', 0)}"
            s_lat = f"{sft_metrics.get('p50_latency_ms', 0)} / {sft_metrics.get('p95_latency_ms', 0)}"
            lines.append(f"| {label} | {b_lat} | {s_lat} | — |")
            continue
        bv = float(base_metrics.get(key, 0.0))
        sv = float(sft_metrics.get(key, 0.0))
        delta = round(sv - bv, 2)
        sign = "+" if delta > 0 else ""
        lines.append(f"| {label} | {bv:.2f}% | **{sv:.2f}%** | {sign}{delta:.2f} pp |")
    return "\n".join(lines) + "\n"
