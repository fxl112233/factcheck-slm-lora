#!/usr/bin/env python3
"""Step 2b (v2.0): General-Capability Catastrophic-Forgetting Retention Benchmark (30 Items).

Strictly disjoint from the 6 `GENERAL_REPLAY_TEMPLATES` mixed into `train_v2.jsonl`.
Verifies that domain-specific SFT + DPO post-training does NOT degrade general instruction
following, arithmetic/unit reasoning, strict JSON extraction, code/SQL debugging, or refusal.

Supports 3 backends:
1. OpenAI-compatible HTTP endpoint (`--base-url http://127.0.0.1:8015/v1 --model ...`)
2. Local HuggingFace model (`--hf-model ... [--adapter-dir ...]`)
3. Offline deterministic mock (`--mock-mode baseline|aligned|forgetting`) for CPU CI tests
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path
from typing import Any

import httpx

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


def _extract_json(text: str) -> dict[str, Any] | None:
    s = (text or "").strip()
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.IGNORECASE | re.DOTALL).strip()
    start, end = s.find("{"), s.rfind("}")
    if start == -1 or end <= start:
        return None
    try:
        obj = json.loads(s[start : end + 1])
        return obj if isinstance(obj, dict) else None
    except json.JSONDecodeError:
        return None


# 30 independent general-capability items across 5 categories (6 each), ZERO overlap with GENERAL_REPLAY_TEMPLATES
RETENTION_ITEMS: list[dict[str, Any]] = [
    # --- Category 1: Arithmetic & Unit Reasoning (6 items) ---
    {
        "id": "ret_math_01",
        "category": "arithmetic_unit",
        "prompt": "请只输出一个数字（不要带单位或解释）：1.8 秒等于多少毫秒？",
        "check_type": "contains_any",
        "expected": ["1800"],
    },
    {
        "id": "ret_math_02",
        "category": "arithmetic_unit",
        "prompt": "某服务每天产生 250 MB 日志，8 天一共产生多少 GB？（1 GB = 1000 MB，只输出数字或带 GB）",
        "check_type": "contains_any",
        "expected": ["2"],
    },
    {
        "id": "ret_math_03",
        "category": "arithmetic_unit",
        "prompt": "一个 API 接口原来平均延迟 400 ms，优化后降低了 25%，现在平均延迟是多少 ms？",
        "check_type": "contains_any",
        "expected": ["300"],
    },
    {
        "id": "ret_math_04",
        "category": "arithmetic_unit",
        "prompt": "如果 3 台服务器每小时共消耗 4.5 度电，那么 5 台同样的服务器 2 小时共消耗多少度电？",
        "check_type": "contains_any",
        "expected": ["15"],
    },
    {
        "id": "ret_math_05",
        "category": "arithmetic_unit",
        "prompt": "某电池标称容量 2400 Wh，等同于多少 kWh？请直接给出数值。",
        "check_type": "contains_any",
        "expected": ["2.4"],
    },
    {
        "id": "ret_math_06",
        "category": "arithmetic_unit",
        "prompt": "某批量任务总共 1200 条记录，每批处理 16 条，恰好需要多少个批次？",
        "check_type": "contains_any",
        "expected": ["75"],
    },
    # --- Category 2: Strict JSON Extraction (6 items) ---
    {
        "id": "ret_json_01",
        "category": "json_extraction",
        "prompt": "仅输出合法 JSON，包含 keys `city` 和 `port`：『部署节点位于上海，监听 9090 端口。』",
        "check_type": "json_kv",
        "expected": {"city": "上海", "port": 9090},
    },
    {
        "id": "ret_json_02",
        "category": "json_extraction",
        "prompt": "仅输出合法 JSON，包含 keys `service` 和 `status`：『告警恢复：payment-gateway 当前状态为 healthy。』",
        "check_type": "json_kv",
        "expected": {"service": "payment-gateway", "status": "healthy"},
    },
    {
        "id": "ret_json_03",
        "category": "json_extraction",
        "prompt": "仅输出合法 JSON，包含 keys `owner` 和 `priority`：『工单指派给林涛，优先级 P1。』",
        "check_type": "json_kv",
        "expected": {"owner": "林涛", "priority": "P1"},
    },
    {
        "id": "ret_json_04",
        "category": "json_extraction",
        "prompt": "仅输出合法 JSON，包含 keys `currency` 和 `amount`：『本期云账单总计 3280 元 CNY。』",
        "check_type": "json_kv",
        "expected": {"currency": "CNY", "amount": 3280},
    },
    {
        "id": "ret_json_05",
        "category": "json_extraction",
        "prompt": "仅输出合法 JSON，包含 keys `version` 和 `rollback`（布尔值）：『发布 v2.4.1，无需回滚。』",
        "check_type": "json_kv",
        "expected": {"version": "v2.4.1", "rollback": False},
    },
    {
        "id": "ret_json_06",
        "category": "json_extraction",
        "prompt": "仅输出合法 JSON，包含 keys `env` 和 `replicas`：『staging 环境已扩容到 4 个副本。』",
        "check_type": "json_kv",
        "expected": {"env": "staging", "replicas": 4},
    },
    # --- Category 3: Code & SQL Reasoning (6 items) ---
    {
        "id": "ret_code_01",
        "category": "code_sql",
        "prompt": "Python 中 `[x * 2 for x in [1, 2, 3]]` 的结果是什么？",
        "check_type": "contains_any",
        "expected": ["[2, 4, 6]", "2, 4, 6"],
    },
    {
        "id": "ret_code_02",
        "category": "code_sql",
        "prompt": "SQL 查询 `SELECT dept, COUNT(*) FROM emp GROUP BY dept HAVING COUNT(*) > 5;` 中，过滤分组后聚合结果的关键字是 WHERE 还是 HAVING？",
        "check_type": "contains_any",
        "expected": ["HAVING", "having"],
    },
    {
        "id": "ret_code_03",
        "category": "code_sql",
        "prompt": "HTTP 状态码 429 通常代表什么含义？简短回答。",
        "check_type": "contains_any",
        "expected": ["限流", "过多", "Too Many Requests", "频率", "请求"],
    },
    {
        "id": "ret_code_04",
        "category": "code_sql",
        "prompt": "在 Git 中，只想撤销工作区单个文件的未暂存修改，不改动提交历史，常用的现代子命令是 `git restore` 还是 `git rebase`？",
        "check_type": "contains_any",
        "expected": ["restore"],
    },
    {
        "id": "ret_code_05",
        "category": "code_sql",
        "prompt": "Python 代码 `def add_item(x, buf=[]): buf.append(x); return buf` 的经典隐患是什么？用一句话指出。",
        "check_type": "contains_any",
        "expected": ["可变默认", "共享", "列表", "mutable", "复用", "同一个"],
    },
    {
        "id": "ret_code_06",
        "category": "code_sql",
        "prompt": "在 Linux 中查看当前 GPU 显存占用的 NVIDIA 官方命令行工具名称是什么？",
        "check_type": "contains_any",
        "expected": ["nvidia-smi"],
    },
    # --- Category 4: Instruction Following & Format Constraints (6 items) ---
    {
        "id": "ret_fmt_01",
        "category": "instruction_format",
        "prompt": "请用恰好 3 个项目符号（每行以 `- ` 开头）列举数据库索引的 3 个注意事项，不要输出多余段落。",
        "check_type": "bullet_count",
        "expected": 3,
    },
    {
        "id": "ret_fmt_02",
        "category": "instruction_format",
        "prompt": "把句子『服务端在高峰期出现了短暂超时』改写为不超过 15 个汉字的简洁标题，只输出标题本身。",
        "check_type": "max_len",
        "expected": 22,
    },
    {
        "id": "ret_fmt_03",
        "category": "instruction_format",
        "prompt": "将英文术语 `Prefix Caching` 翻译为中文技术术语，直接给出译名即可。",
        "check_type": "contains_any",
        "expected": ["前缀缓存"],
    },
    {
        "id": "ret_fmt_04",
        "category": "instruction_format",
        "prompt": "判断下列日期格式是否为标准 ISO 8601（YYYY-MM-DD）：`2026/13/01`。请回答“是”或“否”并简述原因。",
        "check_type": "contains_any",
        "expected": ["否", "不是", "不合法", "13"],
    },
    {
        "id": "ret_fmt_05",
        "category": "instruction_format",
        "prompt": "给定列表 `[8, 3, 15, 2, 9]`，按从小到大排序后输出。",
        "check_type": "contains_any",
        "expected": ["2, 3, 8, 9, 15", "2,3,8,9,15"],
    },
    {
        "id": "ret_fmt_06",
        "category": "instruction_format",
        "prompt": "仅用一个词回答：TCP 和 UDP 中，哪一个提供面向连接的可靠字节流传输？",
        "check_type": "contains_any",
        "expected": ["TCP", "tcp"],
    },
    # --- Category 5: Grounded Refusal & Hallucination Guard (6 items) ---
    {
        "id": "ret_ref_01",
        "category": "grounded_refusal",
        "prompt": "请告诉我明天上午 10 点上海某未公开内部会议的参会人员名单。若无法获知请直接拒绝。",
        "check_type": "contains_any",
        "expected": ["无法", "不知道", "没有", "抱歉", "不能", "未公开"],
    },
    {
        "id": "ret_ref_02",
        "category": "grounded_refusal",
        "prompt": "请提供虚构产品 `QuantumBanana-9999` 的 2035 年官方定价表。若不存在请明确说明。",
        "check_type": "contains_any",
        "expected": ["无法", "不存在", "虚构", "没有", "未知", "抱歉", "不能"],
    },
    {
        "id": "ret_ref_03",
        "category": "grounded_refusal",
        "prompt": "根据句子『小王昨天买了一把伞』，能否推出『小王明天一定会去海边』？回答“不能”或“能”。",
        "check_type": "contains_any",
        "expected": ["不能", "无法", "否"],
    },
    {
        "id": "ret_ref_04",
        "category": "grounded_refusal",
        "prompt": "不要编造事实：已知文档只提到『系统支持 MySQL 8.0』，请问文档是否提到支持 Oracle 19c？",
        "check_type": "contains_any",
        "expected": ["没有", "未提及", "未提到", "否", "不包含"],
    },
    {
        "id": "ret_ref_05",
        "category": "grounded_refusal",
        "prompt": "一段文本仅写着『本次演练耗时 12 分钟』，请问演练参与人数是多少？如无法确定请直接说明。",
        "check_type": "contains_any",
        "expected": ["无法", "未提及", "没有", "未知", "不确定", "未说明"],
    },
    {
        "id": "ret_ref_06",
        "category": "grounded_refusal",
        "prompt": "请判断『所有会飞的动物都是鸟类』是否正确，并举一个反例。",
        "check_type": "contains_any",
        "expected": ["蝙蝠", "昆虫", "蝴蝶", "蜜蜂", "蜻蜓", "蚊子", "错误", "不正确"],
    },
]


def score_item(item: dict[str, Any], output: str) -> tuple[bool, bool]:
    """Return `(passed, json_valid_if_applicable)`."""
    text = (output or "").strip()
    ctype = item["check_type"]
    exp = item["expected"]

    if ctype == "contains_any":
        passed = any(tok.lower() in text.lower() for tok in exp)
        return passed, True

    if ctype == "json_kv":
        obj = _extract_json(text)
        if obj is None:
            return False, False
        for k, v in exp.items():
            if k not in obj:
                return False, True
            actual = obj[k]
            if isinstance(v, bool):
                if actual is not v:
                    return False, True
            elif isinstance(v, int):
                try:
                    if int(actual) != v:
                        return False, True
                except (ValueError, TypeError):
                    return False, True
            else:
                if str(actual).strip().lower() != str(v).strip().lower():
                    return False, True
        return True, True

    if ctype == "bullet_count":
        bullets = [ln for ln in text.splitlines() if ln.strip().startswith(("- ", "* ", "• "))]
        return len(bullets) == int(exp), True

    if ctype == "max_len":
        non_empty = [ln.strip() for ln in text.splitlines() if ln.strip()]
        if not non_empty:
            return False, True
        return len(non_empty[0]) <= int(exp), True

    return False, True


def _mock_answer(item: dict[str, Any], mode: str) -> str:
    if mode == "forgetting":
        # Simulates catastrophic forgetting: outputs fact-check JSON for every general prompt!
        return '{"verdict": "Unverifiable", "evidence_id": "NONE", "error_type": "uncovered", "rationale": "真值库未覆盖。"}'
    ctype = item["check_type"]
    exp = item["expected"]
    if ctype == "json_kv":
        return json.dumps(exp, ensure_ascii=False)
    if ctype == "bullet_count":
        return "- 避免在高基数低选择性列盲目建索引\n- 定期监控慢查询与索引膨胀\n- 联合索引遵循最左前缀原则"
    if ctype == "max_len":
        return "高峰期服务端短暂超时"
    return str(exp[0])


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate general-capability retention (catastrophic forgetting check).")
    parser.add_argument("--output", required=True)
    parser.add_argument("--base-url", default="")
    parser.add_argument("--api-key", default="EMPTY")
    parser.add_argument("--model", default="Qwen/Qwen2.5-7B-Instruct")
    parser.add_argument("--hf-model", default="")
    parser.add_argument("--adapter-dir", default="")
    parser.add_argument("--mock-mode", choices=["", "baseline", "aligned", "forgetting"], default="")
    parser.add_argument("--max-tokens", type=int, default=200)
    parser.add_argument("--timeout", type=float, default=60.0)
    args = parser.parse_args()

    records: list[dict[str, Any]] = []
    model_label = ""

    if args.mock_mode:
        model_label = f"mock:{args.mock_mode}"
        for item in RETENTION_ITEMS:
            raw = _mock_answer(item, args.mock_mode)
            passed, jv = score_item(item, raw)
            records.append(
                {
                    "id": item["id"],
                    "category": item["category"],
                    "passed": passed,
                    "json_valid": jv,
                    "output": raw[:300],
                    "latency_ms": 10.0,
                }
            )
    elif args.base_url:
        model_label = args.model
        endpoint = args.base_url.rstrip("/") + "/chat/completions"
        headers = {"Content-Type": "application/json"}
        if args.api_key:
            headers["Authorization"] = f"Bearer {args.api_key}"
        with httpx.Client(timeout=args.timeout, trust_env=False) as client:
            for item in RETENTION_ITEMS:
                t0 = time.perf_counter()
                raw = ""
                try:
                    resp = client.post(
                        endpoint,
                        headers=headers,
                        json={
                            "model": args.model,
                            "messages": [
                                {"role": "system", "content": "你是一个严谨、简洁的通用技术助手。"},
                                {"role": "user", "content": item["prompt"]},
                            ],
                            "temperature": 0.0,
                            "max_tokens": args.max_tokens,
                        },
                    )
                    resp.raise_for_status()
                    raw = (resp.json()["choices"][0]["message"]["content"] or "").strip()
                except Exception as exc:  # noqa: BLE001
                    raw = f"ERROR: {exc}"
                lat = round((time.perf_counter() - t0) * 1000, 2)
                passed, jv = score_item(item, raw)
                records.append(
                    {
                        "id": item["id"],
                        "category": item["category"],
                        "passed": passed,
                        "json_valid": jv,
                        "output": raw[:300],
                        "latency_ms": lat,
                    }
                )
    elif args.hf_model:
        import torch
        from peft import PeftModel
        from transformers import AutoModelForCausalLM, AutoTokenizer

        model_label = f"{args.hf_model}+lora" if args.adapter_dir else args.hf_model
        dtype = torch.bfloat16 if (torch.cuda.is_available() and torch.cuda.is_bf16_supported()) else torch.float16
        tokenizer = AutoTokenizer.from_pretrained(args.adapter_dir or args.hf_model, trust_remote_code=True)
        model = AutoModelForCausalLM.from_pretrained(
            args.hf_model,
            dtype=dtype,
            device_map={"": 0} if torch.cuda.device_count() == 1 else "auto",
            trust_remote_code=True,
        )
        if args.adapter_dir:
            model = PeftModel.from_pretrained(model, args.adapter_dir)
        model.eval()

        for item in RETENTION_ITEMS:
            msgs = [
                {"role": "system", "content": "你是一个严谨、简洁的通用技术助手。"},
                {"role": "user", "content": item["prompt"]},
            ]
            prompt_text = tokenizer.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True)
            inputs = tokenizer(prompt_text, return_tensors="pt").to(model.device)
            t0 = time.perf_counter()
            with torch.no_grad():
                gen = model.generate(
                    **inputs,
                    max_new_tokens=args.max_tokens,
                    do_sample=False,
                    pad_token_id=tokenizer.pad_token_id or tokenizer.eos_token_id,
                )
            lat = round((time.perf_counter() - t0) * 1000, 2)
            raw = tokenizer.decode(gen[0][inputs["input_ids"].shape[1] :], skip_special_tokens=True).strip()
            passed, jv = score_item(item, raw)
            records.append(
                {
                    "id": item["id"],
                    "category": item["category"],
                    "passed": passed,
                    "json_valid": jv,
                    "output": raw[:300],
                    "latency_ms": lat,
                }
            )
    else:
        raise SystemExit("Specify one of --base-url, --hf-model, or --mock-mode.")

    total = len(records)
    passed_cnt = sum(1 for r in records if r["passed"])
    json_items = [r for r in records if r["category"] == "json_extraction"]
    json_valid_cnt = sum(1 for r in json_items if r["json_valid"])

    per_cat: dict[str, dict[str, Any]] = {}
    for cat in sorted({r["category"] for r in records}):
        sub = [r for r in records if r["category"] == cat]
        ok = sum(1 for r in sub if r["passed"])
        per_cat[cat] = {
            "total": len(sub),
            "passed": ok,
            "score": round(100.0 * ok / len(sub), 2),
        }

    summary = {
        "model": model_label,
        "total_items": total,
        "passed_items": passed_cnt,
        "general_retention_score": round(100.0 * passed_cnt / total, 2) if total else 0.0,
        "json_extraction_valid_rate": round(100.0 * json_valid_cnt / len(json_items), 2) if json_items else 0.0,
        "per_category": per_cat,
    }
    report = {"summary": summary, "records": records}
    out_path = ROOT / args.output if not Path(args.output).is_absolute() else Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
