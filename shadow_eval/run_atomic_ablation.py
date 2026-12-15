#!/usr/bin/env python3
"""Controlled A/B Evaluator: Whole-Passage Direct vs Atomic Claim Decomposition + Per-Claim Retrieval.

Reads:
- `shadow_eval/real_atomic_claims_v3.jsonl` (~383 atomic claims linked to ~118 parent passages)
- Atomic prediction JSONs produced by `shadow_eval/run_real_shadow_eval.py infer`
- Whole-passage baseline prediction JSONs already in `shadow_eval/reports/pred_*.json`

Produces:
1. `atomic_ablation_summary.md`:
   - Table 1: Atomic-Level 4-Model Distribution & Pairwise Agreement (N=~383)
   - Table 2: Apples-to-Apples Passage-Level Before (Whole-Passage) vs After (Atomic Decomposed -> Aggregated) on exact same parent_ids!
   - Table 3: Transition Matrix for `7B-DoRA+RPO` (e.g. Unverifiable -> Supported / Contradicted / Misleading)
2. `atomic_ablation_review_top50.md`:
   - Top 50 highest-value passages where Atomic Decomposition unlocked a new `Contradicted`/`Misleading` catch
     or where `7B-DoRA+RPO` and `Qwen3-14B` disagreed at the atomic level, for quick human verification.
"""

from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path
from typing import Any

VALID_VERDICTS = ("Supported", "Contradicted", "Misleading", "Unverifiable")
SEVERITY_ORDER = {"Contradicted": 4, "Misleading": 3, "Supported": 2, "Unverifiable": 1, "INVALID_JSON": 0}


def aggregate_passage_verdict(claim_verdicts: list[str]) -> str:
    """Standard FactScore/VeriScore passage aggregation: Contradicted > Misleading > Supported > Unverifiable."""
    if not claim_verdicts:
        return "Unverifiable"
    best = max(claim_verdicts, key=lambda v: SEVERITY_ORDER.get(v, 0))
    return best if best in VALID_VERDICTS else "Unverifiable"


def _parse_spec(spec: str) -> tuple[str, Path]:
    label, pstr = spec.split(":", 1)
    return label.strip(), Path(pstr.strip())


def _dist(verdicts: list[str]) -> dict[str, Any]:
    n = len(verdicts) or 1
    c = collections.Counter(verdicts)
    return {
        "n": len(verdicts),
        "S": c.get("Supported", 0),
        "C": c.get("Contradicted", 0),
        "M": c.get("Misleading", 0),
        "U": c.get("Unverifiable", 0),
        "INV": c.get("INVALID_JSON", 0),
        "u_pct": round(100.0 * c.get("Unverifiable", 0) / n, 2),
        "s_pct": round(100.0 * c.get("Supported", 0) / n, 2),
        "alert_pct": round(100.0 * (c.get("Contradicted", 0) + c.get("Misleading", 0)) / n, 2),
        "c_pct": round(100.0 * c.get("Contradicted", 0) / n, 2),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Compare Whole-Passage vs Atomic Claim Decomposition A/B results.")
    parser.add_argument("--atomic-jsonl", default="shadow_eval/real_atomic_claims_v3.jsonl")
    parser.add_argument("--parent-jsonl", default="shadow_eval/real_shadow_eval_400.jsonl")
    parser.add_argument("--atomic-preds", nargs="+", required=True, help="Label:path.json for atomic predictions")
    parser.add_argument("--whole-preds", nargs="+", required=True, help="Label:path.json for whole-passage predictions")
    parser.add_argument("--out-dir", default="shadow_eval/reports_atomic_v3")
    parser.add_argument("--top-review", type=int, default=50)
    args = parser.parse_args()

    atomic_rows = [json.loads(ln) for ln in Path(args.atomic_jsonl).read_text(encoding="utf-8").splitlines() if ln.strip()]
    parent_rows = {
        r["id"]: r
        for r in (json.loads(ln) for ln in Path(args.parent_jsonl).read_text(encoding="utf-8").splitlines() if ln.strip())
    }

    # Group atomic claims by parent_id
    claims_by_parent: dict[str, list[dict[str, Any]]] = collections.defaultdict(list)
    for r in atomic_rows:
        claims_by_parent[r["parent_id"]].append(r)
    parent_ids = sorted(claims_by_parent.keys())

    atomic_models: dict[str, dict[str, dict[str, Any]]] = {}
    atomic_order: list[str] = []
    for spec in args.atomic_preds:
        lbl, p = _parse_spec(spec)
        data = json.loads(p.read_text(encoding="utf-8"))
        atomic_models[lbl] = {x["id"]: x for x in data["predictions"]}
        atomic_order.append(lbl)

    whole_models: dict[str, dict[str, dict[str, Any]]] = {}
    for spec in args.whole_preds:
        lbl, p = _parse_spec(spec)
        data = json.loads(p.read_text(encoding="utf-8"))
        whole_models[lbl] = {x["id"]: x for x in data["predictions"]}

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # Aggregate atomic predictions back to parent_id for every model
    agg_by_model: dict[str, dict[str, str]] = {}
    for lbl in atomic_order:
        mp = atomic_models[lbl]
        agg_by_model[lbl] = {}
        for pid in parent_ids:
            cvs = [mp[c["id"]]["pred_verdict"] for c in claims_by_parent[pid] if c["id"] in mp]
            agg_by_model[lbl][pid] = aggregate_passage_verdict(cvs)

    lines: list[str] = [
        f"# v3.0 原子声明拆分（Atomic Claim Decomposition）线上真实语料 A/B 消融报告",
        "",
        f"- **对齐父段落数（已去重/实体消歧）**：`N_passages = {len(parent_ids)}`（跨 5 真实品牌）",
        f"- **拆解后原子声明总数**：`N_atomic_claims = {len(atomic_rows)}`（均值 `{len(atomic_rows)/max(1,len(parent_ids)):.2f}` 条/段，每条独立精排 Top-4 证据）",
        "- **段落聚合规则**：`Contradicted > Misleading > Supported > Unverifiable`（标准 FactScore/VeriScore 聚合口径）",
        "",
        "## 1. 原子声明级（Atomic-Level）4 模型分布对比",
        "",
        "| 模型 | 原子数 | JSON 合法率 | Supported | Contradicted | Misleading | Unverifiable | Unverifiable 占比 ↓ | 综合告警率 (C+M) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for lbl in atomic_order:
        mp = atomic_models[lbl]
        vs = [mp[r["id"]]["pred_verdict"] for r in atomic_rows if r["id"] in mp]
        jv = sum(1 for r in atomic_rows if r["id"] in mp and mp[r["id"]].get("json_valid"))
        d = _dist(vs)
        lines.append(
            f"| `{lbl}` | {d['n']} | {100*jv/max(1,d['n']):.2f}% | {d['S']} ({d['s_pct']}%) | **{d['C']}** | "
            f"{d['M']} | {d['U']} | **{d['u_pct']}%** | {d['alert_pct']}% |"
        )

    # Atomic-level pairwise agreement
    lines.extend(["", "### 1.1 原子声明级模型间一致率矩阵", ""])
    lines.append("| 模型 A | 模型 B | 4 分类一致率 | 高危(C+M vs S+U)一致率 | A=Supported & B=Contradicted |")
    lines.append("|---|---|---:|---:|---:|")
    for i in range(len(atomic_order)):
        for j in range(i + 1, len(atomic_order)):
            la, lb = atomic_order[i], atomic_order[j]
            ma, mb = atomic_models[la], atomic_models[lb]
            cids = [r["id"] for r in atomic_rows if r["id"] in ma and r["id"] in mb]
            n_c = len(cids) or 1
            ex = sum(1 for k in cids if ma[k]["pred_verdict"] == mb[k]["pred_verdict"])
            bi = sum(
                1
                for k in cids
                if (ma[k]["pred_verdict"] in {"Contradicted", "Misleading"})
                == (mb[k]["pred_verdict"] in {"Contradicted", "Misleading"})
            )
            sc = sum(1 for k in cids if ma[k]["pred_verdict"] == "Supported" and mb[k]["pred_verdict"] == "Contradicted")
            lines.append(f"| `{la}` | `{lb}` | {100*ex/n_c:.2f}% | {100*bi/n_c:.2f}% | {sc} |")

    # Table 2: Apples-to-Apples Passage-Level Before vs After on EXACT same parent_ids
    lines.extend(
        [
            "",
            f"## 2. 同样本端到端 A/B 对照：整段直出 (Before) vs 原子拆分聚合 (After) (`N={len(parent_ids)}`)",
            "",
            "| 模型 | 模式 | Supported | Contradicted | Misleading | Unverifiable | Unverifiable 占比 | 综合告警率 (C+M) |",
            "|---|---|---:|---:|---:|---:|---:|---:|",
        ]
    )
    for lbl in atomic_order:
        if lbl in whole_models:
            w_vs = [whole_models[lbl][pid]["pred_verdict"] for pid in parent_ids if pid in whole_models[lbl]]
            wd = _dist(w_vs)
            lines.append(
                f"| `{lbl}` | Before（整段直出） | {wd['S']} ({wd['s_pct']}%) | {wd['C']} | {wd['M']} | {wd['U']} | {wd['u_pct']}% | {wd['alert_pct']}% |"
            )
        a_vs = [agg_by_model[lbl][pid] for pid in parent_ids]
        ad = _dist(a_vs)
        lines.append(
            f"| `{lbl}` | **After（原子拆分+聚合）** | **{ad['S']} ({ad['s_pct']}%)** | **{ad['C']}** | **{ad['M']}** | **{ad['U']}** | **{ad['u_pct']}%** | **{ad['alert_pct']}%** |"
        )

    # Table 3: Before -> After Transition Matrix for 7B-DoRA+RPO (or primary fine-tuned model)
    primary = next((l for l in atomic_order if "rpo" in l.lower()), atomic_order[0])
    if primary in whole_models:
        trans = collections.Counter()
        for pid in parent_ids:
            if pid not in whole_models[primary]:
                continue
            bv = whole_models[primary][pid]["pred_verdict"]
            av = agg_by_model[primary][pid]
            trans[(bv, av)] += 1
        lines.extend(
            [
                "",
                f"## 3. `{primary}` 段落判决迁移矩阵（Before 整段 → After 原子拆分聚合）",
                "",
                "| Before \\ After | Supported | Contradicted | Misleading | Unverifiable | 行合计 |",
                "|---|---:|---:|---:|---:|---:|",
            ]
        )
        for bv in VALID_VERDICTS:
            row_vals = [trans[(bv, av)] for av in VALID_VERDICTS]
            lines.append(f"| `{bv}` | " + " | ".join(str(x) for x in row_vals) + f" | {sum(row_vals)} |")

    # Table 4: Passage-level agreement between models AFTER atomic decomposition
    lines.extend(["", "## 4. 原子拆分聚合后：段落级模型间一致率对比", ""])
    lines.append("| 模型 A | 模型 B | Before 段落4分类一致率 | After 段落4分类一致率 | After 高危(C+M)一致率 |")
    lines.append("|---|---|---:|---:|---:|")
    for i in range(len(atomic_order)):
        for j in range(i + 1, len(atomic_order)):
            la, lb = atomic_order[i], atomic_order[j]
            n_p = len(parent_ids) or 1
            if la in whole_models and lb in whole_models:
                b_ex = sum(1 for pid in parent_ids if whole_models[la].get(pid, {}).get("pred_verdict") == whole_models[lb].get(pid, {}).get("pred_verdict"))
                b_str = f"{100*b_ex/n_p:.2f}%"
            else:
                b_str = "—"
            a_ex = sum(1 for pid in parent_ids if agg_by_model[la][pid] == agg_by_model[lb][pid])
            a_bi = sum(
                1
                for pid in parent_ids
                if (agg_by_model[la][pid] in {"Contradicted", "Misleading"})
                == (agg_by_model[lb][pid] in {"Contradicted", "Misleading"})
            )
            lines.append(f"| `{la}` | `{lb}` | {b_str} | **{100*a_ex/n_p:.2f}%** | **{100*a_bi/n_p:.2f}%** |")

    (out_dir / "atomic_ablation_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Build Top-50 human review workbook focusing on newly unlocked catches & high-value flips
    scored: list[tuple[int, str, str]] = []
    for pid in parent_ids:
        bv = whole_models.get(primary, {}).get(pid, {}).get("pred_verdict", "?")
        av = agg_by_model[primary][pid]
        score = 0
        tags = []
        if bv == "Unverifiable" and av == "Contradicted":
            score += 120
            tags.append("UNLOCKED_CONTRADICTED")
        elif bv == "Unverifiable" and av == "Misleading":
            score += 95
            tags.append("UNLOCKED_MISLEADING")
        elif bv == "Supported" and av in {"Contradicted", "Misleading"}:
            score += 110
            tags.append("FIXED_FALSE_PASS")
        elif av in {"Contradicted", "Misleading"}:
            score += 60
            tags.append(f"ALERT_{av.upper()}")
        elif bv == "Unverifiable" and av == "Supported":
            score += 35
            tags.append("UNLOCKED_SUPPORTED")
        if score > 0:
            scored.append((score, pid, ",".join(tags)))
    scored.sort(key=lambda x: (-x[0], x[1]))
    picked = scored[: int(args.top_review)]

    rev: list[str] = [
        f"# v3.0 原子拆分新捕获告警与判决跃迁人工复核表（Top {len(picked)}）",
        "",
        f"> 聚焦展示 `{primary}` 在引入原子声明拆分后，从 `Unverifiable / Supported` 跃迁为 **`Contradicted` / `Misleading`** 的高价值真实案例，逐条列出拆分后的每条原子声明与 4 模型对比。",
        "",
    ]
    for rank, (_, pid, tag) in enumerate(picked, start=1):
        prow = parent_rows.get(pid, {})
        bv = whole_models.get(primary, {}).get(pid, {}).get("pred_verdict", "?")
        av = agg_by_model[primary][pid]
        rev.extend(
            [
                f"## #{rank:02d} `{pid}` | 品牌：`{prow.get('brand_name','')}` | 渠道：`{prow.get('channel_name','')}` | `{primary}`: `{bv}` → **`{av}`** (`{tag}`)",
                "",
                f"- **原段落（Before 整段输入）**：\n> {str(prow.get('claim','')).replace(chr(10), chr(10) + '> ')}",
                "",
            ]
        )
        for c in claims_by_parent[pid]:
            cid = c["id"]
            rev.append(f"### 原子声明 `{cid}`：`{c['claim']}`")
            rev.append("| 模型 | Verdict | Evidence | Error Type | Rationale |")
            rev.append("|---|---|---|---|---|")
            for lbl in atomic_order:
                p = atomic_models[lbl].get(cid, {})
                rat = str(p.get("pred_rationale", "")).replace("|", "\\|").replace("\n", " ")
                rev.append(
                    f"| `{lbl}` | **{p.get('pred_verdict','?')}** | `{p.get('pred_evidence_id','')}` | `{p.get('pred_error_type','')}` | {rat} |"
                )
            rev.append("")
        rev.extend(["- [ ] **人工核定**：`真捉虫 / 误报 / 合理支持`（备注：）", "", "---", ""])

    (out_dir / f"atomic_ablation_review_top{len(picked)}.md").write_text("\n".join(rev), encoding="utf-8")
    print(f"[done] Wrote {out_dir / 'atomic_ablation_summary.md'} and {out_dir / f'atomic_ablation_review_top{len(picked)}.md'}")


if __name__ == "__main__":
    main()
