"""Offline v3.5 regression tests. All generated files stay under pytest's temporary directory."""

import importlib
import json
import os
import shutil
import subprocess
import sys
from collections import Counter
from pathlib import Path

import httpx
import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / path) for path in ("scripts", "src", "shadow_eval")]

from factcheck_slm import rlvr_rewards as rewards
from factcheck_slm.schema import (
    FACTCHECK_JSON_SCHEMA, SYSTEM_PROMPT, SYSTEM_PROMPT_COT, VALID_ERROR_TYPES, VALID_VERDICTS,
    build_structured_outputs_extra_body, extract_think_block, format_chat_messages, parse_verdict_json,
)

judge = importlib.import_module("02_eval_benchmark")
sft = importlib.import_module("03_train_qlora")
grpo = importlib.import_module("03d_train_grpo")
cold = importlib.import_module("03e_build_cot_coldstart")
bench = importlib.import_module("06_bench_vllm")
shadow = importlib.import_module("run_real_shadow_eval")


def verdict(label="Supported", evidence="E1", error="none"):
    return json.dumps({"verdict": label, "evidence_id": evidence, "error_type": error, "rationale": "符合约定"})


def cot(length, tail=None):
    return "<think>" + "核" * length + "</think>\n" + (tail if tail is not None else verdict())


def rows(path):
    return list(map(json.loads, path.read_text(encoding="utf-8").splitlines()))


def test_prompt_modes_and_guided_schema():
    fields = dict(brand_name="甲", truth_base="[E1] 3天", claim="72小时")
    assert format_chat_messages(**fields) == shadow.build_messages(fields)
    assert format_chat_messages(**fields)[0]["content"] == SYSTEM_PROMPT
    messages = format_chat_messages(**fields, system_prompt_mode="cot")
    assert messages == shadow.build_messages(fields, "cot")
    assert messages[0]["content"] == SYSTEM_PROMPT_COT
    assert "<think>" in SYSTEM_PROMPT_COT and "<think>" not in SYSTEM_PROMPT
    assert SYSTEM_PROMPT_COT.splitlines()[-1] == SYSTEM_PROMPT.splitlines()[-1]
    assert messages[1] == format_chat_messages(**fields)[1]
    assert build_structured_outputs_extra_body() == {"response_format": {
        "type": "json_schema",
        "json_schema": {"strict": True, "name": "factcheck_verdict", "schema": FACTCHECK_JSON_SCHEMA},
    }}
    schema = FACTCHECK_JSON_SCHEMA
    assert schema["additionalProperties"] is False
    assert set(schema["properties"]) == set(schema["required"]) == set(json.loads(verdict()))
    assert schema["properties"]["verdict"]["enum"] == list(VALID_VERDICTS)
    assert schema["properties"]["error_type"]["enum"] == list(VALID_ERROR_TYPES)
    assert parse_verdict_json('{"verdict":"Supported"}')[0].evidence_id == "NONE"


def test_single_think_and_format_fallbacks():
    assert extract_think_block(" <think> 甲\n乙 </think>  {} ") == ("甲\n乙", True, "{}")
    assert extract_think_block(verdict()) == ("", False, verdict())
    for malformed in ("<think> ", "</think>", "<think> </think>", "preface" + cot(25),
                      cot(25, cot(25)), "<think>" + cot(25) + "</think>"):
        assert not extract_think_block(malformed)[1]
    assert rewards.reward_format([
        cot(15), cot(14), verdict(), cot(30, verdict(error="wrong")), cot(25, "bad"), "", [],
    ]) == [0.5, 0.15, 0.15, -0.5, -0.5, -0.5, -0.5]
    funcs = rewards.build_reward_funcs("standard")
    assert [f.__name__ for f in funcs] == [
        "reward_format", "reward_verdict_risk", "reward_evidence", "reward_error_type", "reward_concise_think",
    ]
    assert funcs[0]([verdict(), "text " + verdict(), cot(30), verdict("invalid"), "bad"]) == [
        0.5, 0.2, 0.2, -0.5, -0.5,
    ]


@pytest.mark.parametrize("gold,scores", [
    ("Supported", [1, -0.4, -0.2, -0.2]),
    ("Contradicted", [-1, 1, 0.2, -0.2]),
    ("Misleading", [-1, 0.2, 1, -0.2]),
    ("Unverifiable", [-0.2, -0.4, -0.2, 1]),
])
def test_verdict_risk_matrix(gold, scores):
    completions = [verdict(label) for label in VALID_VERDICTS] + ["bad"]
    assert rewards.reward_verdict_risk(completions, [gold] * 5) == scores + [-0.2]


def test_evidence_and_gated_error_type():
    predictions = [verdict(evidence=e) for e in (" e1 ", "none", "E2", "NONE", "E3")] + ["bad"]
    assert rewards.reward_evidence(predictions, ["E1", " NONE ", "NONE", "e1", "E1", "NONE"]) == [
        0.4, 0.4, -0.2, -0.2, -0.1, -0.1,
    ]
    assert rewards.reward_error_type(
        [verdict(error=" NONE "), verdict("Contradicted"), "bad", verdict()],
        ["Supported"] * 4, ["none", "none", "none", "fake_sku"],
    ) == [0.25, 0, 0, 0]


def test_conciseness_boundaries_and_trl_calling_convention():
    completions = [cot(n) for n in (24, 25, 220, 221, 360, 361, 450, 451)] + [
        cot(25, verdict("Misleading")), cot(25, cot(30)), cot(25, "bad"),
    ]
    assert rewards.reward_concise_think(completions, ["Supported"] * len(completions)) == [
        0, 0.15, 0.15, 0.05, 0.05, 0, 0, -0.15, 0, 0, 0,
    ]
    inputs = dict(
        prompts=["a", "b"], completions=[cot(25), [{"role": "assistant", "content": cot(25)}]],
        completion_ids=[[1], [2]], hard_category=["x", "y"], gold_verdict=["Supported"] * 2,
        gold_evidence_id=["E1"] * 2, gold_error_type=["none"] * 2,
    )
    for func, score in zip(rewards.build_reward_funcs(), [0.5, 1, 0.4, 0.25, 0.15], strict=True):
        assert func(**inputs) == [score, score]


def test_coldstart_deterministic_grounding_and_holdout_guard(tmp_path, monkeypatch):
    splits = tmp_path / "data/splits"
    splits.mkdir(parents=True)
    for name in ("train_v25.jsonl", "val_v25.jsonl", "manifest_v25.json"):
        shutil.copyfile(ROOT / "data/splits" / name, splits / name)
    monkeypatch.setattr(cold, "ROOT", tmp_path)
    monkeypatch.setattr(sys, "argv", ["cold", "--dry-run"])
    cold.main()
    assert not list(splits.glob("*v35*"))
    monkeypatch.setattr(sys, "argv", ["cold"])
    cold.main()
    for split in ("train", "val"):
        before = rows(splits / f"{split}_v25.jsonl")
        after = rows(splits / f"{split}_v35_cot_coldstart.jsonl")
        for source, row in zip(before, after, strict=True):
            assert row == cold.build_coldstart_row(source)
            if source["sample_type"] != "factcheck":
                assert row == source
                continue
            system, user, assistant = row["messages"]
            assert system["content"] == SYSTEM_PROMPT_COT and user == source["messages"][1]
            think, valid, tail = extract_think_block(assistant["content"])
            assert valid and 40 <= len(think) <= 180
            assert source["brand_name"] in think and source["gold_rationale"] in think
            assert tail == source["messages"][-1]["content"]
            tag = source["gold_evidence_id"]
            if tag != "NONE":
                line = next(line for line in source["truth_base"].splitlines() if line.startswith(f"[{tag}]"))
                assert f"[{tag}]" in think and line.rstrip("。").split("。")[-1] in think
            else:
                assert "NONE" in think and "[E" not in think
    manifest = json.loads((splits / "manifest_v25.json").read_text())
    leaked = dict(before[0], brand_code=manifest["brand_groups"]["test_v25_antishortcut"][0])
    (splits / "val_v25.jsonl").write_text(json.dumps(leaked))
    with pytest.raises(AssertionError, match="ANTI-LEAKAGE"):
        cold.main()


def test_coldstart_compute_first_order_and_length():
    row = {
        "id": "unit_conversion", "brand_name": "甲", "gold_evidence_id": "E2",
        "truth_base": "[E1] 其他条款。\n[E2] 适用条件。等待时间为5分钟。",
    }
    subject = "1. 核验主体：甲（排除竞品干扰）。"
    for rationale, label, error in [
        ("5分钟等于300秒，符合声明。", "Supported", "none"),
        ("5分钟折合300秒，与3000秒相差十倍。", "Contradicted", "numeric_conflict"),
    ]:
        think = cold.build_think_compute_first(dict(
            row, gold_rationale=rationale, gold_verdict=label, gold_error_type=error,
        ))
        assert 35 <= len(think) <= 210
        assert think == (
            f"{subject}2. 官方[E2]载明：等待时间为5分钟。比对声明：{rationale}"
            f"3. 综合结论：{label}（{error}）。"
        )

    think = cold.build_think_compute_first(dict(row, gold_evidence_id="NONE"))
    assert 35 <= len(think) <= 210
    assert think == (
        f"{subject}2. 遍历官方条款，未检索到与声明对应的适用条款，证据记为 NONE。"
        "3. 依据比对结果判定：Unverifiable（uncovered）。"
    )


def test_sft_prompt_preserves_replay_and_target():
    data = rows(ROOT / "data/splits/train_v25.jsonl")
    replay = next(row for row in data if row["sample_type"] == "general_replay")
    original = json.dumps(replay)
    target = data[0]["messages"][-1].copy()
    for mode, prompt in (("cot", SYSTEM_PROMPT_COT), ("standard", SYSTEM_PROMPT)):
        sft._set_prompt_mode(data, mode)
        assert data[0]["messages"][0]["content"] == prompt
        assert data[0]["messages"][-1] == target and json.dumps(replay) == original


def test_grpo_train_only_sampling_records_and_controls(tmp_path):
    cfg = yaml.safe_load((ROOT / "configs/v35_grpo_r1zero_drgrpo.yaml").read_text())
    data = grpo.load_train_rows(cfg)
    assert len(data) == 1008
    counts = Counter(r["hard_category"] for r in data)
    assert counts["competitor_interleaved"] == counts["unit_equivalence"] == 288
    assert grpo.load_train_rows(dict(cfg, max_train_samples=3)) == data[:3]

    class Tokenizer:
        def apply_chat_template(self, messages, tokenize, add_generation_prompt):
            assert not tokenize and add_generation_prompt and len(messages) == 2
            assert messages[0]["content"] == SYSTEM_PROMPT_COT
            return messages[1]["content"]

    record, = grpo.build_records(data[:1], Tokenizer(), "cot")
    assert record.pop("prompt") == data[0]["messages"][1]["content"]
    assert record == {k: data[0][k] for k in ("gold_verdict", "gold_evidence_id", "gold_error_type", "hard_category")}
    options = grpo.grpo_kwargs(cfg)
    assert options["use_vllm"] is False and options["save_total_limit"] == 1
    assert options["epsilon_high"] == 0.28 and options["scale_rewards"] == "none"
    assert options["mask_truncated_completions"] and options["num_iterations"] == 2
    for loss in ("grpo", "dr_grpo", "dapo", "bnpo"):
        assert grpo.grpo_kwargs(dict(cfg, loss_type=loss))["loss_type"] == loss
    mixed = tmp_path / "mixed.jsonl"
    mixed.write_text(json.dumps(dict(data[0], split_group="val")))
    with pytest.raises(ValueError, match="Non-training"):
        grpo.load_train_rows(dict(cfg, train_file=str(mixed)))
    with pytest.raises(ValueError, match="training split"):
        grpo.load_train_rows(dict(cfg, train_file=cfg["val_file"]))


@pytest.mark.parametrize("config", sorted((ROOT / "configs").glob("v35_grpo_*.yaml")), ids=lambda p: p.stem)
def test_grpo_dry_run(config):
    result = subprocess.run(
        [sys.executable, "scripts/03d_train_grpo.py", "--config", config, "--dry-run",
         "--model-override", "local-base", "--init-adapter", "local-adapter"],
        check=True, cwd=ROOT, capture_output=True, text=True,
    )
    assert "[dry-run]" in result.stdout and "model=local-base init_adapter=local-adapter" in result.stdout


def mock_http(monkeypatch, handler):
    client = httpx.AsyncClient
    monkeypatch.setattr(httpx, "AsyncClient", lambda **kw: client(transport=httpx.MockTransport(handler), **kw))


def test_eval_http_flags_and_cot_diagnostics(tmp_path, monkeypatch):
    def handler(request):
        body = json.loads(request.content)
        assert body["messages"][0]["content"] == SYSTEM_PROMPT_COT
        assert body["seed"] == 7 and body["chat_template_kwargs"] == {"enable_thinking": False}
        assert body["response_format"] == build_structured_outputs_extra_body()["response_format"]
        return httpx.Response(200, json={"choices": [{"message": {"content": verdict()}}]})

    mock_http(monkeypatch, handler)
    out = tmp_path / "evaluation.json"
    monkeypatch.setattr(sys, "argv", [
        "judge", "--base-url", "http://test/v1", "--model", "Qwen3", "--system-prompt-mode", "cot",
        "--extra-body-json", '{"seed":7}', "--guided-json", "--split", "data/splits/train_v25.jsonl",
        "--limit", "1", "--output", str(out),
    ])
    judge.main()
    record, = json.loads(out.read_text())["predictions"]
    assert record["json_valid"] and record["has_think"] is False and record["think_chars"] == 0
    row = rows(ROOT / "data/splits/train_v25.jsonl")[0]
    assert "has_think" not in judge._prediction(row, verdict(), 1)
    record = judge._prediction(row, cot(1250), 1, system_prompt_mode="cot")
    assert record["has_think"] and record["think_chars"] == 1250 and record["json_valid"]


def test_shadow_infer_cot(tmp_path, monkeypatch):
    def handler(request):
        assert json.loads(request.content)["messages"][0]["content"] == SYSTEM_PROMPT_COT
        return httpx.Response(200, json={"choices": [{"message": {"content": cot(50)}}]})

    client = httpx.Client
    monkeypatch.setattr(httpx, "Client", lambda **kw: client(transport=httpx.MockTransport(handler), **kw))
    out = tmp_path / "shadow.json"
    monkeypatch.setattr(sys, "argv", [
        "shadow", "infer", "--input", str(ROOT / "data/splits/train_v25.jsonl"), "--limit", "1",
        "--base-url", "http://test/v1", "--system-prompt-mode", "cot", "--output", str(out),
    ])
    shadow.main()
    assert json.loads(out.read_text())["predictions"][0]["pred_verdict"] == "Supported"


def test_bench_two_replicas_and_guided_stream(tmp_path, monkeypatch):
    hosts = []

    def handler(request):
        hosts.append(request.url.host)
        assert request.url.path == "/v1/chat/completions"
        body = json.loads(request.content)
        assert body["response_format"] == build_structured_outputs_extra_body()["response_format"]
        assert body["seed"] == 42 and body["stream"]
        event = {"choices": [{"delta": {"content": verdict()}}],
                 "usage": {"completion_tokens": 8, "prompt_tokens": 20}}
        return httpx.Response(200, text=f"data: {json.dumps(event)}\n\ndata: [DONE]\n\n")

    mock_http(monkeypatch, handler)
    out = tmp_path / "bench.json"
    monkeypatch.setattr(sys, "argv", [
        "bench", "--base-urls", "http://one/v1/, http://two/v1", "--guided-json", "--num-requests", "5",
        "--sla-ttft-ms", "300", "--sla-tpot-ms", "25", "--extra-body-json", '{"seed":42}',
        "--output", str(out), "--split", "data/splits/train_v25.jsonl",
    ])
    bench.main()
    summary = json.loads(out.read_text())
    assert hosts == ["one", "two"] * 7 + ["one"]
    assert summary["cold_warmup"]["requests"] == 10
    run = summary["warm_clustered"]
    assert summary["endpoints_count"] == run["endpoints_count"] == 2
    assert run["sla_ttft_ms"] == 300 and run["sla_tpot_ms"] == 25
    assert run["goodput_pct"] == 100 and run["goodput_rps"] == run["rps"]


def test_sla_goodput_and_percentiles():
    requests = [
        dict(ttft_ms=first, tpot_ms=token, latency_ms=first + 50,
             prompt_tokens=10, cached_tokens=1, completion_tokens=1 if token is None else 2)
        for first, token in [(200, 40), (201, 30), (170, 41), (100, None)]
    ]
    stats = bench._summarize(requests, wall_s=0.5, concurrency=2, num_gpus=1)
    assert stats["goodput_pct"] == 50 and stats["goodput_rps"] == 4
    assert stats["p99_ttft_ms"] == 200.97 and stats["p99_latency_ms"] == 250.97
    assert stats["endpoints_count"] == 1


@pytest.mark.parametrize("mode,flag", [("off", "--no-enable-chunked-prefill"), ("on", "--enable-chunked-prefill")])
def test_serve_env_flags(tmp_path, mode, flag):
    stub = tmp_path / "python"
    stub.write_text('#!/bin/sh\nprintf "%s\\n" "$@"\n')
    stub.chmod(0o755)
    env = dict(os.environ, PATH=f"{tmp_path}:{os.environ['PATH']}", DTYPE="half", KV_CACHE_DTYPE="fp8",
               TP_SIZE="2", CHUNKED_PREFILL=mode, LORA_PATH="adapter path", QUANTIZATION="fp8")
    output = subprocess.check_output(["bash", "scripts/05_serve_vllm.sh"], cwd=ROOT, env=env, text=True)
    args = output.splitlines()[1:]
    assert args[args.index("--kv-cache-dtype") + 1] == "fp8"
    assert args[args.index("--tensor-parallel-size") + 1] == "2"
    assert flag in args and "--enable-prefix-caching" in args
    assert "factcheck-lora=adapter path" in args and "--quantization" in args
