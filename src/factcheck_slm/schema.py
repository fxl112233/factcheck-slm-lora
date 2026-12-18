"""Strict Prompt Templates & Output Schemas for Brand Fact-Checking SLM SFT/Eval.

Design principles:
1. Static Prefix / Dynamic Tail separation: the System Prompt + Official Brand Truth Base
   stay byte-identical across all claims for the same brand so vLLM Automatic Prefix Caching
   (`--enable-prefix-caching`) achieves high KV cache hit rates in private production serving.
2. Four-class taxonomy (`Supported`, `Contradicted`, `Misleading`, `Unverifiable`) prevents
   false alarms on uncovered claims while catching numerical exaggeration, expired IDs,
   metric/scope swaps, and hallucinated SKUs.
"""

from __future__ import annotations

import json
import re
from typing import Literal

from pydantic import BaseModel, Field

VerdictLabel = Literal["Supported", "Contradicted", "Misleading", "Unverifiable"]
VALID_VERDICTS: tuple[VerdictLabel, ...] = (
    "Supported",
    "Contradicted",
    "Misleading",
    "Unverifiable",
)

VALID_ERROR_TYPES = (
    "none", "numeric_conflict", "expired_id", "fake_sku", "scope_swap", "overgeneralization", "uncovered",
)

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


class FactCheckVerdict(BaseModel):
    verdict: VerdictLabel
    evidence_id: str = Field(default="NONE")
    error_type: str = Field(default="none")
    rationale: str = Field(default="", max_length=240)


FACTCHECK_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "verdict": {"type": "string", "enum": list(VALID_VERDICTS)},
        "evidence_id": {"type": "string", "pattern": "^(E[0-9]+|NONE)$"},
        "error_type": {"type": "string", "enum": list(VALID_ERROR_TYPES)},
        "rationale": {"type": "string", "maxLength": 240},
    },
    "required": ["verdict", "evidence_id", "error_type", "rationale"],
    "additionalProperties": False,
}


def build_structured_outputs_extra_body() -> dict:
    return {
        "response_format": {
            "type": "json_schema",
            "json_schema": {"name": "factcheck_verdict", "strict": True, "schema": FACTCHECK_JSON_SCHEMA},
        }
    }


def extract_think_block(raw: str) -> tuple[str, bool, str]:
    """Accept one nonempty leading block. Keep malformed output intact for fallback parsing."""
    text = (raw or "").strip()
    if text.startswith("<think>") and text.count("<think>") == text.count("</think>") == 1:
        think, _, tail = text[len("<think>") :].partition("</think>")
        return think.strip(), bool(think.strip()), tail.strip()
    return "", False, text


def build_user_prompt(*, brand_name: str, truth_base: str, claim: str) -> str:
    """Keep Truth Base in the static leading section and Claim at the dynamic tail (vLLM APC friendly)."""
    return (
        f"【品牌】{brand_name}\n"
        f"【官方事实基准（Truth Base）】\n{truth_base.strip()}\n\n"
        f"【待核验声明（Claim）】\n{claim.strip()}"
    )


def format_chat_messages(
    *,
    brand_name: str,
    truth_base: str,
    claim: str,
    verdict_json: str | None = None,
    system_prompt_mode: str = "standard",
) -> list[dict[str, str]]:
    """Format into standard ChatML / OpenAI messages array for TRL SFTTrainer & vLLM inference."""
    if system_prompt_mode not in ("standard", "cot"):
        raise ValueError(f"Unknown system_prompt_mode: {system_prompt_mode}")
    msgs = [
        {"role": "system", "content": SYSTEM_PROMPT_COT if system_prompt_mode == "cot" else SYSTEM_PROMPT},
        {"role": "user", "content": build_user_prompt(brand_name=brand_name, truth_base=truth_base, claim=claim)},
    ]
    if verdict_json is not None:
        msgs.append({"role": "assistant", "content": verdict_json})
    return msgs


def parse_verdict_json(raw: str) -> tuple[FactCheckVerdict | None, str]:
    """Strictly parse and validate model JSON output; returns `(verdict_or_none, error_msg)`."""
    text = (raw or "").strip()
    if not text:
        return None, "empty_output"
    # Strip thinking tags if a reasoning model emits them despite settings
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
    try:
        return FactCheckVerdict.model_validate(obj), ""
    except Exception as exc:  # noqa: BLE001
        return None, f"schema_validation_error: {exc}"
