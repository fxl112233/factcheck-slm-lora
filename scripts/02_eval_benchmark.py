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
import json
import sys
import time
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.metrics import compute_eval_metrics
from factcheck_slm.schema import format_chat_messages, parse_verdict_json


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


def _eval_openai_http(
    rows: list[dict[str, Any]],
    *,
    base_url: str,
    api_key: str,
    model: str,
    temperature: float,
    max_tokens: int,
    timeout: float,
) -> list[dict[str, Any]]:
    endpoint = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    results: list[dict[str, Any]] = []
    # Sort by brand_code so vLLM Automatic Prefix Caching stays warm across consecutive claims!
    ordered_rows = sorted(rows, key=lambda r: (r.get("brand_code", ""), r.get("id", "")))

    with httpx.Client(timeout=timeout, trust_env=False) as client:
        for idx, row in enumerate(ordered_rows, start=1):
            msgs = format_chat_messages(
                brand_name=row["brand_name"],
                truth_base=row["truth_base"],
                claim=row["claim"],
            )
            t0 = time.perf_counter()
            raw_text = ""
            http_err = ""
            try:
                resp = client.post(
                    endpoint,
                    headers=headers,
                    json={
                        "model": model,
                        "messages": msgs,
                        "temperature": temperature,
                        "max_tokens": max_tokens,
                    },
                )
                resp.raise_for_status()
                raw_text = (resp.json()["choices"][0]["message"]["content"] or "").strip()
            except Exception as exc:  # noqa: BLE001
                http_err = str(exc)
            lat_ms = round((time.perf_counter() - t0) * 1000, 2)

            parsed, parse_err = parse_verdict_json(raw_text)
            results.append(
                {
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
                    "error": http_err or parse_err,
                    "raw_output": raw_text[:400],
                    "latency_ms": lat_ms,
                }
            )
            if idx % 20 == 0 or idx == len(ordered_rows):
                print(f"[eval] {idx}/{len(ordered_rows)} completed (last={lat_ms}ms)")
    return results


def _eval_local_hf(
    rows: list[dict[str, Any]],
    *,
    hf_model: str,
    adapter_dir: str,
    max_tokens: int,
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
        )
        prompt_text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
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
        parsed, parse_err = parse_verdict_json(raw_text)
        results.append(
            {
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
                "error": parse_err,
                "raw_output": raw_text[:400],
                "latency_ms": lat_ms,
            }
        )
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

    if args.mock_mode:
        records = []
        for row in rows:
            t0 = time.perf_counter()
            raw = _mock_predict(row, args.mock_mode)
            lat = round((time.perf_counter() - t0) * 1000 + 12.0, 2)
            parsed, err = parse_verdict_json(raw)
            records.append(
                {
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
                    "error": err,
                    "raw_output": raw[:400],
                    "latency_ms": lat,
                }
            )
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
        )
        model_label = args.model
    elif args.hf_model:
        records = _eval_local_hf(
            rows,
            hf_model=args.hf_model,
            adapter_dir=args.adapter_dir,
            max_tokens=args.max_tokens,
        )
        model_label = f"{args.hf_model}+lora" if args.adapter_dir else args.hf_model
    else:
        raise SystemExit("Specify one of --base-url, --hf-model, or --mock-mode.")

    metrics = compute_eval_metrics(records)
    report = {
        "model": model_label,
        "split": str(split_path),
        "metrics": metrics,
        "predictions": records,
    }
    out_path = ROOT / args.output if not Path(args.output).is_absolute() else Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({"model": model_label, **metrics}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
