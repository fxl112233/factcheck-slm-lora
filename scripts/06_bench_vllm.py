#!/usr/bin/env python3
"""Step 6B: Benchmark Private vLLM Serving Throughput & Automatic Prefix Caching (APC) Speedup.

Compares Cold-Prefix vs Brand-Clustered Warm-Prefix latency (TTFT, P50/P95 e2e latency, output TPS)
against a running OpenAI-compatible vLLM server.

Usage:
  python scripts/06_bench_vllm.py \
      --base-url http://127.0.0.1:8000/v1 \
      --model factcheck-7b-sft \
      --split data/splits/test.jsonl \
      --concurrency 4 \
      --num-requests 32 \
      --output reports/vllm_bench.json
"""

from __future__ import annotations

import argparse
import asyncio
import json
import sys
import time
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.metrics import percentile
from factcheck_slm.schema import format_chat_messages


async def _send_one(
    client: httpx.AsyncClient,
    endpoint: str,
    headers: dict[str, str],
    model: str,
    row: dict[str, Any],
    sem: asyncio.Semaphore,
) -> dict[str, Any]:
    msgs = format_chat_messages(
        brand_name=row["brand_name"],
        truth_base=row["truth_base"],
        claim=row["claim"],
    )
    async with sem:
        t0 = time.perf_counter()
        resp = await client.post(
            endpoint,
            headers=headers,
            json={"model": model, "messages": msgs, "temperature": 0.0, "max_tokens": 200},
        )
        resp.raise_for_status()
        lat_ms = round((time.perf_counter() - t0) * 1000, 2)
        usage = resp.json().get("usage") or {}
        prompt_tok = int(usage.get("prompt_tokens", 0) or 0)
        comp_tok = int(usage.get("completion_tokens", 0) or 0)
        details = usage.get("prompt_tokens_details") or {}
        cached_tok = int(details.get("cached_tokens", 0) or 0)
        return {
            "id": row["id"],
            "brand_code": row["brand_code"],
            "latency_ms": lat_ms,
            "prompt_tokens": prompt_tok,
            "cached_tokens": cached_tok,
            "completion_tokens": comp_tok,
        }


async def _run_batch(
    rows: list[dict[str, Any]],
    *,
    base_url: str,
    api_key: str,
    model: str,
    concurrency: int,
) -> dict[str, Any]:
    endpoint = base_url.rstrip("/") + "/chat/completions"
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    sem = asyncio.Semaphore(max(1, concurrency))
    t_wall = time.perf_counter()
    async with httpx.AsyncClient(timeout=120.0, trust_env=False) as client:
        results = await asyncio.gather(
            *[_send_one(client, endpoint, headers, model, r, sem) for r in rows]
        )
    wall_s = max(1e-6, time.perf_counter() - t_wall)
    lats = [r["latency_ms"] for r in results]
    tot_prompt = sum(r["prompt_tokens"] for r in results)
    tot_cached = sum(r["cached_tokens"] for r in results)
    tot_comp = sum(r["completion_tokens"] for r in results)
    return {
        "requests": len(results),
        "concurrency": concurrency,
        "wall_seconds": round(wall_s, 2),
        "rps": round(len(results) / wall_s, 2),
        "output_tps": round(tot_comp / wall_s, 2),
        "p50_latency_ms": percentile(lats, 50),
        "p95_latency_ms": percentile(lats, 95),
        "prefix_cache_hit_rate_pct": round(100.0 * tot_cached / max(1, tot_prompt), 2),
    }


async def main_async(args: argparse.Namespace) -> None:
    split_path = ROOT / args.split if not Path(args.split).is_absolute() else Path(args.split)
    rows = [
        json.loads(ln)
        for ln in split_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    # Cluster by brand_code to maximize vLLM Automatic Prefix Caching hit rate
    rows = sorted(rows, key=lambda r: (r["brand_code"], r["id"]))[: args.num_requests]

    print(f"[bench] Warming up brand prefixes on {args.base_url} ({args.model})...")
    first_by_brand = list({r["brand_code"]: r for r in rows}.values())
    cold_stats = await _run_batch(
        first_by_brand, base_url=args.base_url, api_key=args.api_key, model=args.model, concurrency=1
    )
    warm_stats = await _run_batch(
        rows, base_url=args.base_url, api_key=args.api_key, model=args.model, concurrency=args.concurrency
    )
    summary = {"model": args.model, "cold_warmup": cold_stats, "warm_clustered": warm_stats}
    out_path = ROOT / args.output if not Path(args.output).is_absolute() else Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark private vLLM serving throughput & APC.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    parser.add_argument("--api-key", default="EMPTY")
    parser.add_argument("--model", default="factcheck-7b-sft")
    parser.add_argument("--split", default="data/splits/test.jsonl")
    parser.add_argument("--concurrency", type=int, default=4)
    parser.add_argument("--num-requests", type=int, default=32)
    parser.add_argument("--output", default="reports/vllm_bench.json")
    args = parser.parse_args()
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
