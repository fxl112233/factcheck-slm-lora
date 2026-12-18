#!/usr/bin/env python3
"""Standalone Unlabeled Real-World Shadow Evaluation & 3-Model Disagreement Review Tool.

PRIVATE ONLY: Intended for running `real_shadow_eval_400.jsonl` on your GPU server
against Base-7B, 7B DoRA+RPO, 7B SFT-on-Mistakes, and Qwen3-14B without needing ES/RAGFlow.

Usage:
  # 1. Inference via OpenAI-compatible vLLM endpoint (recommended, super fast with --concurrency 8):
  python run_real_shadow_eval.py infer \
      --input real_shadow_eval_400.jsonl \
      --base-url http://127.0.0.1:8015/v1 \
      --model factcheck-7b-v25-fp8 \
      --concurrency 8 \
      --output pred_7b_rpo.json

  # 2. Inference via local HuggingFace model (no vLLM needed):
  python run_real_shadow_eval.py infer \
      --input real_shadow_eval_400.jsonl \
      --hf-model ./models/Qwen2.5-7B-Instruct \
      --output pred_7b_base.json

  # 3. Compare 2..4 models and build summary + Top-60 prioritized human review workbook:
  python run_real_shadow_eval.py compare \
      --input real_shadow_eval_400.jsonl \
      --preds "Base-7B:pred_7b_base.json" \
              "7B-DoRA+RPO:pred_7b_rpo.json" \
              "Qwen3-14B:pred_qwen3_14b.json" \
      --out-dir shadow_reports
"""

from __future__ import annotations

import argparse
import collections
import concurrent.futures
import json
import math
import re
import time
from pathlib import Path
from typing import Any

VALID_VERDICTS = ("Supported", "Contradicted", "Misleading", "Unverifiable")

_JUDGE_RULES = (
    "你是一名严谨的企业品牌事实核验专家（Brand Fact-Checking Judge）。\n"
    "任务：严格依据【官方事实基准（Truth Base）】，审查【待核验声明（Claim）】是否准确，并输出严格 JSON。\n"
    "判定四分类标准：\n"
    "1. Supported：声明中的数值、型号、证书编号、服务边界与官方事实基准完全一致（含等价单位换算）。\n"
    "2. Contradicted：声明与官方事实存在明确冲突（如数值夸大/写劣、编造不存在的型号/参数、引用已过期废止的旧证书编号、将产品属性张冠李戴）。\n"
    "3. Misleading：声明偷换口径或以偏概全（如将“合作资源”偷换为“直连”、将“部分核心城市/特定SKU”泛化为“全国/全系列”、隐瞒关键前置条件）。\n"
    "4. Unverifiable：官方事实基准未提及该信息，既无法证实也无法证伪（严禁靠脑补判对或硬判错）。\n\n"
    "硬性约束：\n"
    "- 严禁出现“老好人放行偏差”：只要数值、口径或编号与官方事实不一致，必须判为 Contradicted 或 Misleading，绝不因语气正面而判 Supported。\n"
)
_VERDICT_TEMPLATE = (
    '{"verdict":"Supported|Contradicted|Misleading|Unverifiable","evidence_id":"E1或NONE","error_type":"none|numeric_conflict|expired_id|fake_sku|scope_swap|overgeneralization|uncovered","rationale":"不超过60字的精准依据说明"}'
)
SYSTEM_PROMPT = (
    _JUDGE_RULES
    + "- 输出必须为单行合法 JSON，不要包含 Markdown 代码围栏或额外解释，字段严格为：\n"
    + _VERDICT_TEMPLATE
)
SYSTEM_PROMPT_COT = (
    _JUDGE_RULES
    + "- 先在唯一的 <think>...</think> 中简洁分步核验：区分目标品牌、实体与竞品，核对精确数值和单位换算、"
    "证书编号与 SKU 型号，检查适用范围和前置条件，标明相关证据编号 [E*]，无依据时用 NONE。\n"
    "- 再换行输出单行合法 JSON，不要包含 Markdown 代码围栏或额外解释，字段严格为：\n"
    + _VERDICT_TEMPLATE
)


def build_messages(row: dict[str, Any], system_prompt_mode: str = "standard") -> list[dict[str, str]]:
    user_prompt = (
        f"【品牌】{row['brand_name']}\n"
        f"【官方事实基准（Truth Base）】\n{row['truth_base'].strip()}\n\n"
        f"【待核验声明（Claim）】\n{row['claim'].strip()}"
    )
    return [
        {"role": "system", "content": SYSTEM_PROMPT_COT if system_prompt_mode == "cot" else SYSTEM_PROMPT},
        {"role": "user", "content": user_prompt},
    ]


def parse_verdict_json(raw: str) -> tuple[dict[str, str] | None, str]:
    text = (raw or "").strip()
    if not text:
        return None, "empty_output"
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL).strip()
    if text.startswith("```"):
        text = re.sub(r"^```[a-zA-Z]*\s*|\s*```$", "", text).strip()
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end <= start:
        return None, "no_json_object"
    try:
        obj = json.loads(text[start : end + 1])
    except json.JSONDecodeError as exc:
        return None, f"json_decode_error: {exc.msg}"
    if not isinstance(obj, dict):
        return None, "json_not_object"
    verdict = str(obj.get("verdict", "")).strip()
    if verdict not in VALID_VERDICTS:
        return None, f"invalid_verdict: {verdict}"
    return {
        "verdict": verdict,
        "evidence_id": str(obj.get("evidence_id", "NONE")).strip(),
        "error_type": str(obj.get("error_type", "none")).strip(),
        "rationale": str(obj.get("rationale", "")).strip()[:240],
    }, ""


def percentile(values: list[float], pct: float) -> float:
    if not values:
        return 0.0
    s = sorted(values)
    if len(s) == 1:
        return round(s[0], 2)
    rank = (pct / 100.0) * (len(s) - 1)
    lo, hi = int(math.floor(rank)), int(math.ceil(rank))
    return round(s[lo] + (s[hi] - s[lo]) * (rank - lo), 2)


def _infer_openai(
    rows: list[dict[str, Any]],
    *,
    base_url: str,
    api_key: str,
    model: str,
    concurrency: int,
    max_tokens: int,
    timeout: float,
    disable_thinking: bool,
    system_prompt_mode: str = "standard",
) -> list[dict[str, Any]]:
    import httpx

    endpoint = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    def _one(row: dict[str, Any]) -> dict[str, Any]:
        msgs = build_messages(row, system_prompt_mode)
        body: dict[str, Any] = {
            "model": model,
            "messages": msgs,
            "temperature": 0.0,
            "max_tokens": max_tokens,
        }
        if disable_thinking:
            body["chat_template_kwargs"] = {"enable_thinking": False}
        t0 = time.perf_counter()
        raw_text, http_err = "", ""
        try:
            with httpx.Client(timeout=timeout, trust_env=False) as client:
                r = client.post(endpoint, headers=headers, json=body)
                r.raise_for_status()
                raw_text = (r.json()["choices"][0]["message"]["content"] or "").strip()
        except Exception as exc:  # noqa: BLE001
            http_err = str(exc)
        lat = round((time.perf_counter() - t0) * 1000, 2)
        parsed, perr = parse_verdict_json(raw_text)
        return {
            "id": row["id"],
            "brand_code": row["brand_code"],
            "channel_name": row.get("channel_name", ""),
            "pred_verdict": parsed["verdict"] if parsed else "INVALID_JSON",
            "pred_evidence_id": parsed["evidence_id"] if parsed else "",
            "pred_error_type": parsed["error_type"] if parsed else "",
            "pred_rationale": parsed["rationale"] if parsed else "",
            "json_valid": parsed is not None,
            "error": http_err or perr,
            "raw_output": raw_text[:450],
            "latency_ms": lat,
        }

    out: list[dict[str, Any]] = []
    t_start = time.perf_counter()
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, concurrency)) as ex:
        futs = [ex.submit(_one, r) for r in rows]
        for idx, fut in enumerate(concurrent.futures.as_completed(futs), start=1):
            out.append(fut.result())
            if idx % 40 == 0 or idx == len(rows):
                print(f"[vllm] {idx}/{len(rows)} completed ({time.perf_counter()-t_start:.1f}s)")
    out.sort(key=lambda r: r["id"])
    return out


def _infer_hf(
    rows: list[dict[str, Any]],
    *,
    hf_model: str,
    adapter_dir: str,
    max_tokens: int,
    disable_thinking: bool,
    system_prompt_mode: str = "standard",
) -> list[dict[str, Any]]:
    import inspect
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer

    dtype = torch.bfloat16 if (torch.cuda.is_available() and torch.cuda.is_bf16_supported()) else torch.float16
    tokenizer = AutoTokenizer.from_pretrained(adapter_dir or hf_model, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        hf_model,
        dtype=dtype,
        device_map={"": 0} if torch.cuda.device_count() == 1 else "auto",
        trust_remote_code=True,
    )
    if adapter_dir:
        from peft import PeftModel

        model = PeftModel.from_pretrained(model, adapter_dir)
    model.eval()

    tpl_params = inspect.signature(tokenizer.apply_chat_template).parameters
    out: list[dict[str, Any]] = []
    t_start = time.perf_counter()
    for idx, row in enumerate(rows, start=1):
        msgs = build_messages(row, system_prompt_mode)
        tpl_kwargs: dict[str, Any] = {"tokenize": False, "add_generation_prompt": True}
        if disable_thinking and "enable_thinking" in tpl_params:
            tpl_kwargs["enable_thinking"] = False
        prompt_text = tokenizer.apply_chat_template(msgs, **tpl_kwargs)
        inputs = tokenizer(prompt_text, return_tensors="pt").to(model.device)
        t0 = time.perf_counter()
        with torch.no_grad():
            gen = model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                do_sample=False,
                pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
            )
        lat = round((time.perf_counter() - t0) * 1000, 2)
        raw_text = tokenizer.decode(gen[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()
        parsed, perr = parse_verdict_json(raw_text)
        out.append(
            {
                "id": row["id"],
                "brand_code": row["brand_code"],
                "channel_name": row.get("channel_name", ""),
                "pred_verdict": parsed["verdict"] if parsed else "INVALID_JSON",
                "pred_evidence_id": parsed["evidence_id"] if parsed else "",
                "pred_error_type": parsed["error_type"] if parsed else "",
                "pred_rationale": parsed["rationale"] if parsed else "",
                "json_valid": parsed is not None,
                "error": perr,
                "raw_output": raw_text[:450],
                "latency_ms": lat,
            }
        )
        if idx % 40 == 0 or idx == len(rows):
            print(f"[hf] {idx}/{len(rows)} completed ({time.perf_counter()-t_start:.1f}s)")
    out.sort(key=lambda r: r["id"])
    return out


def _infer_mock(rows: list[dict[str, Any]], mode: str) -> list[dict[str, Any]]:
    out = []
    for idx, r in enumerate(rows):
        if mode == "base":
            v = "Supported" if idx % 3 != 0 else "Unverifiable"
        else:
            v = ("Supported", "Contradicted", "Misleading", "Unverifiable")[idx % 4]
        raw = json.dumps(
            {
                "verdict": v,
                "evidence_id": "NONE" if v == "Unverifiable" else "E1",
                "error_type": "none" if v == "Supported" else "numeric_conflict",
                "rationale": f"mock:{mode} sample verdict",
            },
            ensure_ascii=False,
        )
        parsed, err = parse_verdict_json(raw)
        out.append(
            {
                "id": r["id"],
                "brand_code": r["brand_code"],
                "channel_name": r.get("channel_name", ""),
                "pred_verdict": parsed["verdict"] if parsed else "INVALID_JSON",
                "pred_evidence_id": parsed["evidence_id"] if parsed else "",
                "pred_error_type": parsed["error_type"] if parsed else "",
                "pred_rationale": parsed["rationale"] if parsed else "",
                "json_valid": parsed is not None,
                "error": err,
                "raw_output": raw,
                "latency_ms": 15.0,
            }
        )
    return out


def summarize_predictions(preds: list[dict[str, Any]]) -> dict[str, Any]:
    n = len(preds)
    jv = sum(1 for p in preds if p["json_valid"])
    v_cnt = collections.Counter(p["pred_verdict"] for p in preds)
    lats = [float(p["latency_ms"]) for p in preds]
    by_brand: dict[str, dict[str, int]] = {}
    for b in sorted({p["brand_code"] for p in preds}):
        sub = [p for p in preds if p["brand_code"] == b]
        by_brand[b] = dict(collections.Counter(p["pred_verdict"] for p in sub))
    return {
        "total": n,
        "json_valid_rate": round(100.0 * jv / n, 2) if n else 0.0,
        "verdict_counts": {v: v_cnt.get(v, 0) for v in (*VALID_VERDICTS, "INVALID_JSON")},
        "alert_rate_pct": round(100.0 * (v_cnt.get("Contradicted", 0) + v_cnt.get("Misleading", 0)) / n, 2) if n else 0.0,
        "contradicted_rate_pct": round(100.0 * v_cnt.get("Contradicted", 0) / n, 2) if n else 0.0,
        "p50_latency_ms": percentile(lats, 50),
        "p95_latency_ms": percentile(lats, 95),
        "by_brand": by_brand,
    }


def cmd_infer(args: argparse.Namespace) -> None:
    rows = [json.loads(ln) for ln in Path(args.input).read_text(encoding="utf-8").splitlines() if ln.strip()]
    if args.limit > 0:
        rows = rows[: args.limit]
    disable_thinking = args.no_think or ("qwen3" in (args.model + args.hf_model).lower())

    if args.mock_mode:
        preds = _infer_mock(rows, args.mock_mode)
        label = f"mock:{args.mock_mode}"
    elif args.base_url:
        preds = _infer_openai(
            rows,
            base_url=args.base_url,
            api_key=args.api_key,
            model=args.model,
            concurrency=args.concurrency,
            max_tokens=args.max_tokens,
            timeout=args.timeout,
            disable_thinking=disable_thinking,
            system_prompt_mode=args.system_prompt_mode,
        )
        label = args.model
    elif args.hf_model:
        preds = _infer_hf(
            rows,
            hf_model=args.hf_model,
            adapter_dir=args.adapter_dir,
            max_tokens=args.max_tokens,
            disable_thinking=disable_thinking,
            system_prompt_mode=args.system_prompt_mode,
        )
        label = f"{args.hf_model}+lora" if args.adapter_dir else args.hf_model
    else:
        raise SystemExit("Specify one of --base-url, --hf-model, or --mock-mode.")

    summary = summarize_predictions(preds)
    out = {"model": label, "input": args.input, "summary": summary, "predictions": preds}
    out_p = Path(args.output)
    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(json.dumps(out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"model": label, **summary}, ensure_ascii=False, indent=2))


def cmd_compare(args: argparse.Namespace) -> None:
    rows = [json.loads(ln) for ln in Path(args.input).read_text(encoding="utf-8").splitlines() if ln.strip()]
    row_by_id = {r["id"]: r for r in rows}

    models: list[tuple[str, dict[str, Any], dict[str, dict[str, Any]]]] = []
    for spec in args.preds:
        label, pstr = spec.split(":", 1)
        data = json.loads(Path(pstr.strip()).read_text(encoding="utf-8"))
        by_id = {p["id"]: p for p in data["predictions"]}
        models.append((label.strip(), data["summary"], by_id))

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    # 1. Summary Markdown
    lines = [
        f"# 真实线上 GEO 回复影子评测对比报告 (N={len(rows)})",
        "",
        "> 说明：本报告基于 `E:\\压缩\\replay` 真实多渠道回答 + `19000` 混合检索精排 Top-5 证据端到端生成，仅用于内部验收，**严禁上传至公开仓库**。",
        "",
        "## 1. 各模型判决分布与延迟汇总",
        "",
        "| 模型 | JSON 合法率 | Supported | Contradicted | Misleading | Unverifiable | 综合告警率 (C+M) | P50 / P95 (ms) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for label, s, _ in models:
        vc = s["verdict_counts"]
        lines.append(
            f"| `{label}` | {s['json_valid_rate']:.2f}% | {vc['Supported']} | **{vc['Contradicted']}** | "
            f"{vc['Misleading']} | {vc['Unverifiable']} | {s['alert_rate_pct']:.2f}% | "
            f"{s['p50_latency_ms']} / {s['p95_latency_ms']} |"
        )

    # Pairwise agreement matrix
    lines.extend(["", "## 2. 模型间一致率矩阵（4分类完全一致 / 高危二分类一致）", ""])
    lines.append("| 模型 A | 模型 B | 对齐样本数 | 4 分类一致率 | 高危(C+M vs S+U)一致率 | A判Supported而B判Contradicted |")
    lines.append("|---|---|---:|---:|---:|---:|")
    for i in range(len(models)):
        for j in range(i + 1, len(models)):
            la, _, ma = models[i]
            lb, _, mb = models[j]
            common = sorted(set(ma.keys()) & set(mb.keys()))
            exact = sum(1 for k in common if ma[k]["pred_verdict"] == mb[k]["pred_verdict"])
            bin_ok = sum(
                1
                for k in common
                if (ma[k]["pred_verdict"] in {"Contradicted", "Misleading"})
                == (mb[k]["pred_verdict"] in {"Contradicted", "Misleading"})
            )
            a_sup_b_con = sum(
                1 for k in common if ma[k]["pred_verdict"] == "Supported" and mb[k]["pred_verdict"] == "Contradicted"
            )
            n_c = len(common) or 1
            lines.append(
                f"| `{la}` | `{lb}` | {len(common)} | {100*exact/n_c:.2f}% | {100*bin_ok/n_c:.2f}% | **{a_sup_b_con}** |"
            )

    # Per-brand Contradicted / Misleading breakdown
    brands = sorted({r["brand_code"] for r in rows})
    lines.extend(["", "## 3. 分品牌告警分布 (Contradicted / Misleading)", ""])
    lines.append("| 品牌 | 样本数 | " + " | ".join(f"`{m[0]}` (C / M / S / U)" for m in models) + " |")
    lines.append("|---|---:|" + "|".join("---" for _ in models) + "|")
    for b in brands:
        b_n = sum(1 for r in rows if r["brand_code"] == b)
        cells = []
        for _, s, _ in models:
            bc = s.get("by_brand", {}).get(b, {})
            cells.append(f"{bc.get('Contradicted',0)} / {bc.get('Misleading',0)} / {bc.get('Supported',0)} / {bc.get('Unverifiable',0)}")
        lines.append(f"| `{b}` | {b_n} | " + " | ".join(cells) + " |")

    (out_dir / "shadow_summary.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 2. Prioritized Top-60 Human Review Workbook
    # Priority scoring:
    #   +100 if Base passed Supported while another model flagged Contradicted (highest-value sycophancy catch!)
    #   +60  if models disagree on Contradicted/Misleading vs Supported/Unverifiable
    #   +30  if any model flagged Contradicted
    #   +15  if models disagree on 4-class verdict
    scored_ids: list[tuple[int, str, str]] = []
    all_ids = sorted(row_by_id.keys())
    base_map = models[0][2]
    for cid in all_ids:
        verdicts = [m[2].get(cid, {}).get("pred_verdict", "MISSING") for m in models]
        if len(set(verdicts)) == 1 and verdicts[0] in {"Supported", "Unverifiable"}:
            continue
        score = 0
        tags = []
        if base_map.get(cid, {}).get("pred_verdict") == "Supported" and "Contradicted" in verdicts[1:]:
            score += 100
            tags.append("BASE_PASSED_VS_CONTRADICTED")
        risk_flags = {v in {"Contradicted", "Misleading"} for v in verdicts}
        if len(risk_flags) > 1:
            score += 60
            tags.append("RISK_DISAGREEMENT")
        if "Contradicted" in verdicts:
            score += 30
            tags.append("CONTRADICTED_ALERT")
        if len(set(verdicts)) > 1:
            score += 15
            tags.append("VERDICT_DIFF")
        scored_ids.append((score, cid, ",".join(tags) or "ALERT"))

    scored_ids.sort(key=lambda x: (-x[0], x[1]))
    # Cap per brand to ensure balanced review across all 5 brands
    top_k = int(args.top_review)
    picked: list[tuple[int, str, str]] = []
    brand_cap = collections.Counter()
    per_brand_limit = max(12, top_k // max(1, len(brands)) + 4)
    for item in scored_ids:
        b = row_by_id[item[1]]["brand_code"]
        if brand_cap[b] < per_brand_limit:
            picked.append(item)
            brand_cap[b] += 1
        if len(picked) >= top_k:
            break

    rev_lines = [
        f"# 真实线上样本人工快速抽检复核表（Top {len(picked)} 高价值分歧与高危告警）",
        "",
        "> 排序逻辑：优先展示 **Base 放行 (`Supported`) 但微调模型抓出硬冲突 (`Contradicted`)** 的样本、**7B RPO 与 14B 意见分歧样本**、以及跨 5 个品牌的高危告警。对照下方 `[E1]~[E5]` 官方证据，10–15 分钟即可完成人工验收。",
        "",
    ]
    for rank, (sc, cid, tag) in enumerate(picked, start=1):
        row = row_by_id[cid]
        rev_lines.extend(
            [
                f"## #{rank:02d} `{cid}` | 品牌：`{row['brand_name']}` | 渠道：`{row.get('channel_name','')}` | 标签：`{tag}`",
                "",
                f"- **原问题**：{row.get('question_content', '')}",
                f"- **待核验声明（Claim）**：\n> {row['claim'].replace(chr(10), chr(10) + '> ')}",
                "",
                "- **19000 精排官方证据（Truth Base）**：",
                "```text",
                row["truth_base"],
                "```",
                "",
                "| 模型 | Verdict | Evidence | Error Type | Rationale |",
                "|---|---|---|---|---|",
            ]
        )
        for label, _, mp in models:
            p = mp.get(cid, {})
            rat = str(p.get("pred_rationale", "")).replace("|", "\\|").replace("\n", " ")
            rev_lines.append(
                f"| `{label}` | **{p.get('pred_verdict','?')}** | `{p.get('pred_evidence_id','')}` | `{p.get('pred_error_type','')}` | {rat} |"
            )
        rev_lines.extend(["", "- [ ] **人工核定**：`Supported` / `Contradicted` / `Misleading` / `Unverifiable`（备注：）", "", "---", ""])

    (out_dir / f"shadow_human_review_top{top_k}.md").write_text("\n".join(rev_lines), encoding="utf-8")
    print(f"[done] Wrote {out_dir / 'shadow_summary.md'} and {out_dir / f'shadow_human_review_top{top_k}.md'}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Private real-world GEO shadow eval runner.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_inf = sub.add_parser("infer", help="Run one model on real_shadow_eval_400.jsonl")
    p_inf.add_argument("--input", required=True)
    p_inf.add_argument("--output", required=True)
    p_inf.add_argument("--base-url", default="")
    p_inf.add_argument("--api-key", default="EMPTY")
    p_inf.add_argument("--model", default="")
    p_inf.add_argument("--hf-model", default="")
    p_inf.add_argument("--adapter-dir", default="")
    p_inf.add_argument("--mock-mode", choices=["", "base", "rpo"], default="")
    p_inf.add_argument("--concurrency", type=int, default=8)
    p_inf.add_argument("--max-tokens", type=int, default=256)
    p_inf.add_argument("--timeout", type=float, default=90.0)
    p_inf.add_argument("--limit", type=int, default=0)
    p_inf.add_argument("--system-prompt-mode", choices=["standard", "cot"], default="standard")
    p_inf.add_argument("--no-think", action="store_true")

    p_cmp = sub.add_parser("compare", help="Compare 2..4 model prediction JSONs")
    p_cmp.add_argument("--input", required=True)
    p_cmp.add_argument("--preds", nargs="+", required=True, help="Specs like 'Base-7B:pred_base.json'")
    p_cmp.add_argument("--out-dir", default="shadow_reports")
    p_cmp.add_argument("--top-review", type=int, default=60)

    args = parser.parse_args()
    if args.cmd == "infer":
        cmd_infer(args)
    else:
        cmd_compare(args)


if __name__ == "__main__":
    main()
