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
import random
import sys
import time
from collections import defaultdict
from itertools import islice, zip_longest
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.chat import extra_body, positive_int
from factcheck_slm.metrics import percentile
from factcheck_slm.schema import build_structured_outputs_extra_body, format_chat_messages


def _balanced_sample(rows: list[dict[str, Any]], count: int) -> list[dict[str, Any]]:
    brands = defaultdict(list)
    for row in rows:
        if row.get("sample_type", "factcheck") == "factcheck":
            brands[row["brand_code"]].append(row)
    rounds = zip_longest(*brands.values())
    return list(islice((row for group in rounds for row in group if row is not None), count))


async def _send_one(
    client: httpx.AsyncClient,
    endpoint: str,
    headers: dict[str, str],
    model: str,
    row: dict[str, Any],
    sem: asyncio.Semaphore,
    extra: dict[str, Any] | None = None,
) -> dict[str, Any]:
    msgs = format_chat_messages(
        brand_name=row["brand_name"],
        truth_base=row["truth_base"],
        claim=row["claim"],
    )
    payload = {
        "model": model, "messages": msgs, "temperature": 0.0, "max_tokens": 200, **(extra or {}),
        "stream": True, "stream_options": {"include_usage": True},
    }
    first = last = None
    usage = {}
    async with sem:
        start = time.perf_counter()
        async with client.stream("POST", endpoint, headers=headers, json=payload) as response:
            response.raise_for_status()
            async for line in response.aiter_lines():
                if not line.startswith("data:"):
                    continue
                data = line[5:].strip()
                if data == "[DONE]":
                    break
                if not data:
                    continue
                event = json.loads(data)
                if "error" in event:
                    raise RuntimeError(event["error"])
                usage = event.get("usage") or usage
                for choice in event.get("choices", []):
                    delta = choice.get("delta") or {}
                    if delta.get("content") or delta.get("reasoning_content") or delta.get("reasoning"):
                        last = time.perf_counter()
                        if first is None:
                            first = last
            end = time.perf_counter()
    if first is None or "completion_tokens" not in usage:
        raise ValueError(f"Incomplete SSE response for {row['id']}: expected output and usage")
    count = int(usage["completion_tokens"])
    details = usage.get("prompt_tokens_details") or {}
    return {
        "id": row["id"],
        "brand_code": row["brand_code"],
        "latency_ms": (end - start) * 1000,
        "ttft_ms": (first - start) * 1000,
        "tpot_ms": (last - first) * 1000 / (count - 1) if count > 1 else None,
        "prompt_tokens": int(usage["prompt_tokens"]),
        "cached_tokens": int(details.get("cached_tokens") or 0),
        "completion_tokens": count,
    }


async def _run_batch(
    rows: list[dict[str, Any]],
    *,
    base_url: str,
    api_key: str,
    model: str,
    concurrency: int,
    num_gpus: int = 1,
    extra: dict[str, Any] | None = None,
    base_urls: list[str] | None = None,
    sla_ttft_ms: float = 200.0,
    sla_tpot_ms: float = 40.0,
) -> dict[str, Any]:
    endpoints = [url.rstrip("/") + "/chat/completions" for url in base_urls or [base_url]]
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"
    sem = asyncio.Semaphore(max(1, concurrency))
    async with httpx.AsyncClient(timeout=120.0, trust_env=False) as client:
        t_wall = time.perf_counter()
        results = await asyncio.gather(
            *(_send_one(client, endpoints[i % len(endpoints)], headers, model, row, sem, extra)
              for i, row in enumerate(rows))
        )
        wall_s = max(1e-6, time.perf_counter() - t_wall)
    return _summarize(results, wall_s, concurrency, num_gpus, sla_ttft_ms, sla_tpot_ms, len(endpoints))


def _summarize(
    results: list[dict[str, Any]], wall_s: float, concurrency: int, num_gpus: int,
    sla_ttft_ms: float = 200.0, sla_tpot_ms: float = 40.0, endpoints_count: int = 1,
) -> dict[str, Any]:
    ttfts = [r["ttft_ms"] for r in results]
    tpots = [r["tpot_ms"] for r in results if r["tpot_ms"] is not None]
    lats = [r["latency_ms"] for r in results]
    tot_prompt = sum(r["prompt_tokens"] for r in results)
    tot_cached = sum(r["cached_tokens"] for r in results)
    tot_comp = sum(r["completion_tokens"] for r in results)
    # One-token responses have no inter-token interval, so only TTFT applies.
    good = sum(
        r["ttft_ms"] <= sla_ttft_ms and (r["tpot_ms"] is None or r["tpot_ms"] <= sla_tpot_ms)
        for r in results
    )
    return {
        "requests": len(results),
        "concurrency": concurrency,
        "wall_seconds": round(wall_s, 6),
        "num_gpus": num_gpus,
        "endpoints_count": endpoints_count,
        "sla_ttft_ms": sla_ttft_ms,
        "sla_tpot_ms": sla_tpot_ms,
        "goodput_pct": round(100.0 * good / len(results), 2),
        "goodput_rps": round(good / wall_s, 2),
        "gpu_seconds_per_1k_requests": round(wall_s * num_gpus / len(results) * 1000, 4),
        "p50_ttft_ms": percentile(ttfts, 50),
        "p95_ttft_ms": percentile(ttfts, 95),
        "p99_ttft_ms": percentile(ttfts, 99),
        "p50_tpot_ms": percentile(tpots, 50) if tpots else None,
        "p95_tpot_ms": percentile(tpots, 95) if tpots else None,
        "rps": round(len(results) / wall_s, 2),
        "output_tps": round(tot_comp / wall_s, 2),
        "p50_latency_ms": percentile(lats, 50),
        "p95_latency_ms": percentile(lats, 95),
        "p99_latency_ms": percentile(lats, 99),
        "prefix_cache_hit_rate_pct": round(100.0 * tot_cached / max(1, tot_prompt), 2),
    }


async def main_async(args: argparse.Namespace) -> None:
    split_path = ROOT / args.split if not Path(args.split).is_absolute() else Path(args.split)
    rows = [
        json.loads(ln)
        for ln in split_path.read_text(encoding="utf-8").splitlines()
        if ln.strip()
    ]
    rows = _balanced_sample(rows, args.num_requests)
    if not rows:
        raise ValueError("No fact-check rows in split")
    urls = [url.strip() for url in args.base_urls.split(",") if url.strip()] or [args.base_url]
    extra = extra_body(args.model, args.extra_body_json)
    if args.guided_json:
        extra.update(build_structured_outputs_extra_body())
    options = dict(
        base_url=args.base_url, base_urls=urls, api_key=args.api_key, model=args.model,
        num_gpus=args.num_gpus, extra=extra, sla_ttft_ms=args.sla_ttft_ms, sla_tpot_ms=args.sla_tpot_ms,
    )
    first_by_brand = list({r["brand_code"]: r for r in reversed(rows)}.values())
    # Each replica owns a separate prefix cache.
    warmup = [row for row in first_by_brand for _ in urls]
    cold_stats = await _run_batch(warmup, concurrency=1, **options)
    clustered = sorted(rows, key=lambda r: (r["brand_code"], r["id"]))
    shuffled = rows.copy()
    random.Random(42).shuffle(shuffled)
    modes = ["clustered", "random"] if args.traffic_mode == "both" else [args.traffic_mode]
    runs = []
    summary = {"model": args.model, "endpoints_count": len(urls), "cold_warmup": cold_stats, "runs": runs}
    for concurrency in args.concurrencies or [args.concurrency]:
        for mode in modes:
            batch = clustered if mode == "clustered" else shuffled
            stats = await _run_batch(batch, concurrency=concurrency, **options)
            runs.append({"traffic_mode": mode, **stats})
            if mode == "clustered":
                summary.setdefault("warm_clustered", stats)
    out_path = ROOT / args.output if not Path(args.output).is_absolute() else Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="Benchmark private vLLM serving throughput & APC.")
    parser.add_argument("--base-url", default="http://127.0.0.1:8000/v1")
    parser.add_argument("--base-urls", default="", help="Comma-separated replica URLs, overrides --base-url")
    parser.add_argument("--guided-json", action="store_true")
    parser.add_argument("--sla-ttft-ms", type=float, default=200.0)
    parser.add_argument("--sla-tpot-ms", type=float, default=40.0)
    parser.add_argument("--api-key", default="EMPTY")
    parser.add_argument("--model", default="factcheck-7b-sft")
    parser.add_argument("--split", default="data/splits/test.jsonl")
    parser.add_argument("--concurrency", type=positive_int, default=4)
    parser.add_argument("--concurrencies", type=lambda s: [positive_int(c) for c in s.split(",")])
    parser.add_argument("--traffic-mode", choices=["clustered", "random", "both"], default="clustered")
    parser.add_argument("--num-gpus", type=positive_int, default=1)
    parser.add_argument("--extra-body-json", default="")
    parser.add_argument("--num-requests", type=positive_int, default=32)
    parser.add_argument("--output", default="reports/vllm_bench.json")
    args = parser.parse_args()
    asyncio.run(main_async(args))


if __name__ == "__main__":
    main()
