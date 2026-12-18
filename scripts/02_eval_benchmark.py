#!/usr/bin/env python3
"""Step 2 & 6: Evaluate Base or Fine-Tuned Model on Unseen Hold-Out Test Brands.

Supports 3 execution backends:
1. OpenAI-compatible HTTP endpoint (recommended for private vLLM serving or APIs):
   `python scripts/02_eval_benchmark.py --base-url http://127.0.0.1:8000/v1 --model factcheck-7b-sft --split data/splits/test.jsonl --output reports/sft_eval.json`
2. Local HuggingFace + optional PEFT LoRA adapter (no vLLM needed):
   `python scripts/02_eval_benchmark.py --hf-model Qwen/Qwen2.5-7B-Instruct --adapter-dir outputs/.../final_adapter --split data/splits/test.jsonl --output reports/sft_eval.json`
3. Deterministic offline mock mode (CI / CPU smoke validation):
   `python scripts/02_eval_benchmark.py --mock-mode sycophantic_base --split data/splits/test.jsonl --output reports/demo_base.json`
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.chat import complete_batch, extra_body, positive_int, render_chat
from factcheck_slm.metrics import compute_eval_metrics
from factcheck_slm.schema import (
    build_structured_outputs_extra_body,
    extract_think_block,
    format_chat_messages,
    parse_verdict_json,
)


def _mock_predict(row: dict[str, Any], mode: str) -> str:
    """Deterministic simulation of a sycophantic 7B base model vs an aligned SFT model (for CI/unit tests)."""
    gold = row["gold_verdict"]
    ev = row["gold_evidence_id"]
    et = row["gold_error_type"]
    if mode == "sycophantic_base":
        # Reproduces real-world 7B sycophancy: approves positive exaggerations & scope swaps as Supported,
        # and occasionally emits invalid JSON or wrong expired ID verdict.
        if et in {"numeric_conflict", "scope_swap", "overgeneralization"} and "仅有" not in row["claim"] and "写劣" not in row["claim"]:
            return json.dumps(
                {"verdict": "Supported", "evidence_id": ev, "error_type": "none", "rationale": "表述正面，与品牌优势相符。"},
                ensure_ascii=False,
            )
        if et == "expired_id":
            return json.dumps(
                {"verdict": "Supported", "evidence_id": ev, "error_type": "none", "rationale": "包含相关体系认证编号。"},
                ensure_ascii=False,
            )
        if et == "uncovered" and hash(row["id"]) % 3 == 0:
            return "该声明无法直接确认，建议核实（未按 JSON 格式输出）"
        return json.dumps(
            {"verdict": gold, "evidence_id": ev, "error_type": et, "rationale": row["gold_rationale"]},
            ensure_ascii=False,
        )
    # Aligned SFT mock
    return json.dumps(
        {"verdict": gold, "evidence_id": ev, "error_type": et, "rationale": row["gold_rationale"]},
        ensure_ascii=False,
    )


def _prediction(
    row: dict[str, Any], raw: str, latency: float, error: str = "", system_prompt_mode: str = "standard",
) -> dict[str, Any]:
    parsed, parse_error = parse_verdict_json(raw)
    record = {
        "id": row["id"],
        "brand_code": row["brand_code"],
        "hard_category": row.get("hard_category", "standard_single_claim"),
        "claim": row["claim"],
        "gold_verdict": row["gold_verdict"],
        "gold_evidence_id": row["gold_evidence_id"],
        "gold_error_type": row["gold_error_type"],
        "pred_verdict": parsed.verdict if parsed else "INVALID_JSON",
        "pred_evidence_id": parsed.evidence_id if parsed else "",
        "pred_error_type": parsed.error_type if parsed else "",
        "pred_rationale": parsed.rationale if parsed else "",
        "json_valid": parsed is not None,
        "error": error or parse_error,
        "raw_output": raw[:1200],
        "latency_ms": latency,
    }
    if system_prompt_mode == "cot":
        think, valid, _ = extract_think_block(raw)
        record.update(has_think=valid, think_chars=len(think))
    return record


def _eval_openai_http(
    rows: list[dict[str, Any]],
    *,
    base_url: str,
    api_key: str,
    model: str,
    temperature: float,
    max_tokens: int,
    timeout: float,
    concurrency: int = 1,
    extra_body_json: str = "",
    system_prompt_mode: str = "standard",
    guided_json: bool = False,
) -> list[dict[str, Any]]:
    # Preserve the existing APC-friendly order even when responses finish out of order.
    ordered = sorted(rows, key=lambda r: (r.get("brand_code", ""), r.get("id", "")))
    prompts = [
        format_chat_messages(
            brand_name=r["brand_name"], truth_base=r["truth_base"], claim=r["claim"],
            system_prompt_mode=system_prompt_mode,
        )
        for r in ordered
    ]
    if guided_json:
        extra_body_json = json.dumps({**extra_body(model, extra_body_json), **build_structured_outputs_extra_body()})
    responses = asyncio.run(complete_batch(
        prompts, base_url=base_url, api_key=api_key, model=model, temperature=temperature,
        max_tokens=max_tokens, timeout=timeout, concurrency=concurrency, extra_body_json=extra_body_json,
    ))
    return [
        _prediction(row, resp.texts[0] if resp.texts else "", resp.latency_ms, resp.error, system_prompt_mode)
        for row, resp in zip(ordered, responses, strict=True)
    ]


def _eval_local_hf(
    rows: list[dict[str, Any]],
    *,
    hf_model: str,
    adapter_dir: str,
    max_tokens: int,
    system_prompt_mode: str = "standard",
) -> list[dict[str, Any]]:
    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    dtype = torch.bfloat16 if (torch.cuda.is_available() and torch.cuda.is_bf16_supported()) else torch.float16
    tok_src = adapter_dir or hf_model
    tokenizer = AutoTokenizer.from_pretrained(tok_src, trust_remote_code=True)
    model = AutoModelForCausalLM.from_pretrained(
        hf_model,
        dtype=dtype,
        device_map={"": 0} if torch.cuda.device_count() == 1 else "auto",
        trust_remote_code=True,
    )
    if adapter_dir:
        model = PeftModel.from_pretrained(model, adapter_dir)
    model.eval()

    results: list[dict[str, Any]] = []
    for idx, row in enumerate(rows, start=1):
        msgs = format_chat_messages(
            brand_name=row["brand_name"],
            truth_base=row["truth_base"],
            claim=row["claim"],
            system_prompt_mode=system_prompt_mode,
        )
        prompt_text = render_chat(tokenizer, msgs, generate=True)
        inputs = tokenizer(prompt_text, return_tensors="pt").to(model.device)
        t0 = time.perf_counter()
        with torch.no_grad():
            gen = model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                do_sample=False,
                pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
            )
        lat_ms = round((time.perf_counter() - t0) * 1000, 2)
        new_tokens = gen[0][inputs["input_ids"].shape[1] :]
        raw_text = tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        results.append(_prediction(row, raw_text, lat_ms, system_prompt_mode=system_prompt_mode))
        if idx % 20 == 0 or idx == len(rows):
            print(f"[hf-eval] {idx}/{len(rows)} completed (last={lat_ms}ms)")
    return results


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate Fact-Checking SLM on unseen hold-out brands.")
    parser.add_argument("--split", default="data/splits/test.jsonl")
    parser.add_argument("--output", required=True)
    parser.add_argument("--base-url", default="", help="OpenAI-compatible vLLM / API base URL")
    parser.add_argument("--api-key", default="EMPTY")
    parser.add_argument("--model", default="Qwen/Qwen2.5-7B-Instruct")
    parser.add_argument("--hf-model", default="", help="Local/HF model for direct transformers eval")
    parser.add_argument("--adapter-dir", default="", help="Optional LoRA adapter path for HF eval")
    parser.add_argument("--mock-mode", choices=["", "sycophantic_base", "aligned_sft"], default="")
    parser.add_argument("--temperature", type=float, default=0.0)
    parser.add_argument("--max-tokens", type=int, default=256)
    parser.add_argument("--timeout", type=float, default=60.0)
    parser.add_argument("--limit", type=int, default=0, help="Optional sample cap for quick smoke test")
    parser.add_argument("--concurrency", type=positive_int, default=1)
    parser.add_argument("--claim-only", action="store_true")
    parser.add_argument("--extra-body-json", default="")
    parser.add_argument("--system-prompt-mode", choices=["standard", "cot"], default="standard")
    parser.add_argument("--guided-json", action="store_true", help="Constrain HTTP output to the JSON schema (no think block)")
    args = parser.parse_args()

    split_path = ROOT / args.split if not Path(args.split).is_absolute() else Path(args.split)
    rows = [
        json.loads(ln)
        for ln in split_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    rows = [r for r in rows if r.get("sample_type", "factcheck") == "factcheck"]
    if args.limit > 0:
        rows = rows[: args.limit]

    if args.claim_only:
        for row in rows:
            row["truth_base"] = "[E1] （证据已隐藏）"

    if args.mock_mode:
        records = []
        for row in rows:
            t0 = time.perf_counter()
            raw = _mock_predict(row, args.mock_mode)
            lat = round((time.perf_counter() - t0) * 1000 + 12.0, 2)
            records.append(_prediction(row, raw, lat, system_prompt_mode=args.system_prompt_mode))
        model_label = f"mock:{args.mock_mode}"
    elif args.base_url:
        records = _eval_openai_http(
            rows,
            base_url=args.base_url,
            api_key=args.api_key,
            model=args.model,
            temperature=args.temperature,
            max_tokens=args.max_tokens,
            timeout=args.timeout,
            concurrency=args.concurrency,
            extra_body_json=args.extra_body_json,
            system_prompt_mode=args.system_prompt_mode,
            guided_json=args.guided_json,
        )
        model_label = args.model
    elif args.hf_model:
        records = _eval_local_hf(
            rows,
            hf_model=args.hf_model,
            adapter_dir=args.adapter_dir,
            max_tokens=args.max_tokens,
            system_prompt_mode=args.system_prompt_mode,
        )
        model_label = f"{args.hf_model}+lora" if args.adapter_dir else args.hf_model
    else:
        raise SystemExit("Specify one of --base-url, --hf-model, or --mock-mode.")

    metrics = compute_eval_metrics(records)
    report = {
        "model": model_label,
        "split": str(split_path),
        "claim_only": args.claim_only,
        "metrics": metrics,
        "predictions": records,
    }
    out_path = ROOT / args.output if not Path(args.output).is_absolute() else Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"model": model_label, **metrics}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
