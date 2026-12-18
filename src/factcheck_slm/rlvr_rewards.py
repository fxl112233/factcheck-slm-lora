"""Deterministic, independently logged fact-checking rewards for TRL GRPOTrainer."""

from __future__ import annotations

from collections.abc import Callable
from functools import wraps
from typing import Any

from factcheck_slm.schema import VALID_ERROR_TYPES, extract_think_block, parse_verdict_json

Completion = str | list[dict[str, Any]]
_CONFLICT = {"Contradicted", "Misleading"}


def _text(completion: Completion) -> str:
    if isinstance(completion, str):
        return completion
    if not completion:
        return ""
    return completion[-1].get("content") or ""


def reward_format(completions: list[Completion], prompt_mode: str = "cot", **kwargs) -> list[float]:
    if prompt_mode not in ("cot", "standard"):
        raise ValueError(f"Unknown prompt mode: {prompt_mode}")
    scores = []
    for completion in completions:
        raw = _text(completion).strip()
        if prompt_mode == "cot":
            think, valid, tail = extract_think_block(raw)
            if not valid or len(think) < 15:
                pred, _ = parse_verdict_json(raw)
                scores.append(0.15 if pred else -0.50)
                continue
            pred, _ = parse_verdict_json(tail)
            scores.append(0.50 if pred and pred.error_type in VALID_ERROR_TYPES else -0.50)
        else:
            pred, _ = parse_verdict_json(raw)
            if not pred or pred.error_type not in VALID_ERROR_TYPES:
                scores.append(-0.50)
            elif raw.startswith("{") and raw.endswith("}") and len(raw.splitlines()) == 1:
                scores.append(0.50)
            else:
                scores.append(0.20)
    return scores


def reward_verdict_risk(completions: list[Completion], gold_verdict: list[str], **kwargs) -> list[float]:
    scores = []
    for completion, gold in zip(completions, gold_verdict, strict=True):
        pred, _ = parse_verdict_json(_text(completion))
        label = pred.verdict if pred else None
        if label == gold:
            scores.append(1.00)
        elif gold in _CONFLICT and label == "Supported":
            scores.append(-1.00)
        elif gold in {"Supported", "Unverifiable"} and label == "Contradicted":
            scores.append(-0.40)
        elif gold in _CONFLICT and label in _CONFLICT:
            scores.append(0.20)
        else:
            scores.append(-0.20)
    return scores


def reward_evidence(completions: list[Completion], gold_evidence_id: list[str], **kwargs) -> list[float]:
    scores = []
    for completion, gold in zip(completions, gold_evidence_id, strict=True):
        pred, _ = parse_verdict_json(_text(completion))
        if not pred:
            scores.append(-0.10)
            continue
        actual, expected = pred.evidence_id.strip().upper(), gold.strip().upper()
        if actual == expected:
            scores.append(0.40)
        elif "NONE" in (actual, expected):
            scores.append(-0.20)
        else:
            scores.append(-0.10)
    return scores


def reward_error_type(
    completions: list[Completion], gold_verdict: list[str], gold_error_type: list[str], **kwargs
) -> list[float]:
    scores = []
    for completion, gold, error in zip(completions, gold_verdict, gold_error_type, strict=True):
        pred, _ = parse_verdict_json(_text(completion))
        match = pred and pred.verdict == gold and pred.error_type.strip().lower() == error.strip().lower()
        scores.append(0.25 if match else 0.0)
    return scores


def reward_concise_think(completions: list[Completion], gold_verdict: list[str], **kwargs) -> list[float]:
    scores = []
    for completion, gold in zip(completions, gold_verdict, strict=True):
        think, valid, tail = extract_think_block(_text(completion))
        pred, _ = parse_verdict_json(tail)
        length = len(think) if valid and pred and pred.verdict == gold else 0
        if 25 <= length <= 220:
            scores.append(0.15)
        elif 220 < length <= 360:
            scores.append(0.05)
        elif length > 450:
            scores.append(-0.15)
        else:
            scores.append(0.0)
    return scores


def build_reward_funcs(prompt_mode: str = "cot") -> list[Callable]:
    @wraps(reward_format)
    def format_score(completions, **kwargs):
        return reward_format(completions, prompt_mode=prompt_mode, **kwargs)

    return [format_score, reward_verdict_risk, reward_evidence, reward_error_type, reward_concise_think]
