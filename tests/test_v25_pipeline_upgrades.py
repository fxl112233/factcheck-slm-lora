"""Regression coverage for the v2.5 study without a live endpoint or production writes."""

import asyncio
import importlib
import json
import subprocess
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path
from types import SimpleNamespace

import httpx
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
ret = importlib.import_module("02b_eval_general_retention")
bench = importlib.import_module("06_bench_vllm")
miner = importlib.import_module("03b_mine_dpo_pairs")
judge = importlib.import_module("02_eval_benchmark")


def run(*args):
    return subprocess.run([sys.executable, *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def read_rows(path):
    return list(map(json.loads, path.read_text(encoding="utf-8").splitlines()))


def test_strict_grading():
    items = {r["id"]: r for r in ret.RETENTION_ITEMS}
    numeric = items["ret_math_02"]
    for wrong in ("20", "12", "2.5", "-2", "0.2", "2,000", "2e3", "foo2", "2x", "2 * 10 = 20"):
        assert not ret.score_item(numeric, wrong)[0]
    assert ret.score_item(numeric, "2 GB")[0]
    length = items["ret_fmt_02"]
    assert ret.score_item(length, "字" * 15)[0]
    assert not ret.score_item(length, "字" * 16)[0]
    assert not ret.score_item(length, "字" * 15 + "\na")[0]
    item = items["ret_json_01"]
    valid = json.dumps(item["expected"])
    assert ret.score_item(item, "\n" + valid) == (True, True)
    for text in ("Answer " + valid, valid + ".", "~~~" + valid, "```json\n" + valid + "\n```"):
        assert ret.score_item(item, text) == (False, False)


def test_gsm8k_extraction_and_scores(tmp_path):
    assert ret.extract_gsm8k_answer("3 + 5 = 8\n#### -1,200.50") == Decimal("-1200.50")
    assert ret.extract_gsm8k_answer(r"First 3, then \boxed{21}.") == 21
    assert ret.extract_gsm8k_answer("20 / 10 = 2 dollars.") == 2
    assert ret.extract_gsm8k_answer("unavailable") is None
    assert not ret.score_item({"expected": 2, "check_type": "gsm8k"}, "2 * 10 = 20")[0]
    out = tmp_path / "retention.json"
    run("scripts/02b_eval_general_retention.py", "--mock-mode", "baseline", "--output", out,
        "--gsm8k-split", "data/splits/ext_gsm8k_50.jsonl")
    report = json.loads(out.read_text())
    for name in ("chinese_strict_30", "gsm8k_50", "combined_80"):
        assert report["summary"][name] == 100
    assert len(report["records"]) == 80 and all(r["passed"] for r in report["records"])


def mock_endpoint(monkeypatch, handler):
    client = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client(transport=httpx.MockTransport(handler), **kw))


def test_claim_only_concurrency_and_order(monkeypatch, tmp_path):
    active = peak = 0

    async def handler(request):
        nonlocal active, peak
        body = json.loads(request.content)
        assert body["chat_template_kwargs"]["enable_thinking"] is False
        assert "[E1] （证据已隐藏）\n\n【待核验声明" in body["messages"][1]["content"]
        active += 1
        peak = max(active, peak)
        await asyncio.sleep(0.01 if active == 1 else 0)
        active -= 1
        return httpx.Response(200, json={"choices": [{"message": {"content": "x" * 1300}}]})

    mock_endpoint(monkeypatch, handler)
    out = tmp_path / "claims.json"
    monkeypatch.setattr(sys, "argv", ["judge", "--base-url", "http://test", "--concurrency", "2",
                        "--claim-only", "--limit", "5", "--output", str(out),
                        "--extra-body-json", '{"chat_template_kwargs":{"enable_thinking":false}}'])
    judge.main()
    predictions = json.loads(out.read_text())["predictions"]
    assert peak == 2
    assert all(len(r["raw_output"]) == 1200 for r in predictions)
    keys = [(r["brand_code"], r["id"]) for r in predictions]
    assert keys == sorted(keys)


def test_strict_sampling_canonical_pairs_and_matched_sft(monkeypatch, tmp_path):
    inputs = []
    for split in ("train", "val"):
        row = read_rows(ROOT / f"data/splits/{split}_v25.jsonl")[0]
        gold = json.loads(row["messages"][-1]["content"])
        row["messages"][-1]["content"] = json.dumps(dict(reversed(gold.items())), indent=2)
        path = tmp_path / f"{split}.jsonl"
        path.write_text(json.dumps(row))
        inputs.append(str(path))

    def handler(request):
        body = json.loads(request.content)
        assert body["n"] == 6 and body["temperature"] == 0.7
        assert body["chat_template_kwargs"] == {"enable_thinking": False}
        wrong = '{"rationale": "原 文", "error_type":"none", "evidence_id": "E1", "verdict": "Supported"}'
        other = wrong.replace("Supported", "Contradicted")
        choices = [{"message": {"content": s}} for s in ["bad", wrong, other] * 2]
        return httpx.Response(200, json={"choices": choices})

    mock_endpoint(monkeypatch, handler)
    sft = tmp_path / "sft.jsonl"
    monkeypatch.setattr(sys, "argv", ["mine", "--train-split", inputs[0], "--val-split", inputs[1],
                        "--sample-base-url", "http://test/v1", "--sample-model", "Qwen3-4B",
                        "--strict-on-policy", "--sft-mistakes-out", str(sft), "--out-dir", str(tmp_path)])
    miner.main()
    pairs = read_rows(tmp_path / "dpo_train_v25.jsonl")
    assert len(pairs) == len(read_rows(sft)) == 1
    pair = pairs[0]
    assert pair["source"] == "on_policy_mistake"
    assert read_rows(sft)[0]["messages"] == pair["prompt_messages"] + [{"role": "assistant", "content": pair["chosen"]}]
    for key in ("chosen", "rejected"):
        obj = json.loads(pair[key])
        assert list(obj) == ["verdict", "evidence_id", "error_type", "rationale"]
        assert pair[key] == json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    assert "原 文" in pair["rejected"]
    assert json.loads(pair["rejected"])["verdict"] != pair["gold_verdict"]
    assert miner._best_mistake(read_rows(Path(inputs[0]))[0], [pair["chosen"]]) is None


@pytest.mark.parametrize("brand", ["aurora_lake", "axis_forge", "dew_craft", "helix_robotics", "solaris_grid"])
def test_all_holdouts_blocked(brand):
    with pytest.raises(AssertionError, match="ANTI-LEAKAGE"):
        miner.mine_dpo_split([{"brand_code": brand}], forbidden_brands=set(), eval_report_path=None,
                             include_contrastive=True, contrastive_ratio=1, seed=42)


def test_sse_latency_and_token_math(monkeypatch):
    ticks = iter([1.0, 1.1, 1.14, 1.18])
    monkeypatch.setattr(bench, "time", SimpleNamespace(perf_counter=lambda: next(ticks)))

    def handler(request):
        payload = json.loads(request.content)
        assert payload["stream"] and payload["stream_options"] == {"include_usage": True}
        assert payload["seed"] == 42
        events = [
            {"choices": [{"delta": {"role": "assistant", "content": ""}}]},
            {"choices": [{"delta": {"content": "a"}}]},
            {"choices": [{"delta": {"content": "bc"}}]},
            {"choices": [], "usage": {"completion_tokens": 3, "prompt_tokens": 10,
                                       "prompt_tokens_details": {"cached_tokens": 8}}},
        ]
        stream = "".join(f"data: {json.dumps(event)}\n\n" for event in events) + "data: [DONE]\n\n"
        return httpx.Response(200, text=stream)

    async def send():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as client:
            row = {"id": "x", "brand_code": "b", "brand_name": "B", "truth_base": "x", "claim": "y"}
            return await bench._send_one(client, "http://test", {}, "m", row, asyncio.Semaphore(1), {"seed": 42})

    result = asyncio.run(send())
    stats = bench._summarize([result], wall_s=0.25, concurrency=1, num_gpus=2)
    assert stats["p50_ttft_ms"] == 100
    assert stats["p95_tpot_ms"] == 20
    assert stats["p95_latency_ms"] == 180
    assert stats["prefix_cache_hit_rate_pct"] == 80
    assert stats["rps"] == 4 and stats["output_tps"] == 12
    assert stats["gpu_seconds_per_1k_requests"] == 500


def test_round_robin_all_brands():
    rows = read_rows(ROOT / "data/splits/test_v25_antishortcut.jsonl")
    sample = bench._balanced_sample(sorted(rows, key=lambda r: r["brand_code"]), 32)
    counts = Counter(r["brand_code"] for r in sample)
    assert set(counts) == miner.HELD_OUT
    assert sorted(counts.values()) == [6, 6, 6, 7, 7]
    assert len({r["id"] for r in sample}) == 32


def test_traffic_sweep_reuses_identical_sample(monkeypatch, tmp_path):
    batches = []

    async def capture(rows, **kwargs):
        batches.append([r["id"] for r in rows])
        return {"concurrency": kwargs["concurrency"]}

    out = tmp_path / "sweep.json"
    monkeypatch.setattr(bench, "_run_batch", capture)
    monkeypatch.setattr(sys, "argv", ["bench", "--concurrencies", "1,4", "--traffic-mode", "both",
                                      "--num-requests", "16", "--output", str(out)])
    bench.main()
    runs = json.loads(out.read_text())["runs"]
    assert [(r["concurrency"], r["traffic_mode"]) for r in runs] == [
        (1, "clustered"), (1, "random"), (4, "clustered"), (4, "random")
    ]
    warmup, clustered, shuffled, repeat_clustered, repeat_shuffled = batches
    assert len(warmup) == 3
    assert clustered == repeat_clustered and shuffled == repeat_shuffled
    assert clustered != shuffled and sorted(clustered) == sorted(shuffled)


def test_v25_config_dry_runs(tmp_path):
    run("scripts/03b_mine_dpo_pairs.py", "--out-dir", tmp_path,
        "--sft-mistakes-out", tmp_path / "sft_mistakes_v25.jsonl")
    pairs = read_rows(tmp_path / "dpo_train_v25.jsonl")
    assert pairs and len(pairs) == len(read_rows(tmp_path / "sft_mistakes_v25.jsonl"))
    for pair in pairs:
        for field in ("chosen", "rejected"):
            assert pair[field] == json.dumps(json.loads(pair[field]), ensure_ascii=False, separators=(",", ":"))
    configs = {p.stem: yaml.safe_load(p.read_text()) for p in (ROOT / "configs").glob("v25_*.yaml")}
    assert len(configs) >= 5
    assert configs["v25_bf16_dora_7b"] == dict(configs["v25_bf16_lora_7b"], use_dora=True,
                                              output_dir="outputs/v25-bf16-dora-7b")
    for name, cfg in configs.items():
        assert cfg["precision"] == "bf16" and cfg["use_4bit"] is False
        config = ROOT / "configs" / f"{name}.yaml"
        # Only redirect the files produced by the miner, keeping the real v2.5 train/val data.
        if "mistakes" in name or "dpo" in name:
            cfg = cfg.copy()
            for key in ("train_file", "val_file"):
                generated = tmp_path / Path(cfg[key]).name
                if generated.exists():
                    cfg[key] = str(generated)
            config = tmp_path / config.name
            config.write_text(yaml.safe_dump(cfg))
        script = "scripts/03c_train_dpo.py" if "dpo" in name else "scripts/03_train_qlora.py"
        assert "[dry-run]" in run(script, "--config", config, "--dry-run")
    qwen = "/home/fangxiaolin/models/Qwen3-4B"
    assert f"model={qwen}" in run("scripts/03_train_qlora.py", "--config", "configs/v25_bf16_lora_7b.yaml",
                                 "--model-override", qwen, "--dry-run")
