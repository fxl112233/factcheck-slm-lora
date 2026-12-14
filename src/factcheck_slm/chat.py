"""Shared local chat rendering and ordered OpenAI-compatible batch inference."""

from __future__ import annotations

import argparse
import asyncio
import json
import time
from typing import Any, NamedTuple

import httpx


def render_chat(tokenizer: Any, messages: list[dict[str, str]], *, generate: bool) -> str:
    # Qwen3's empty thinking block belongs to the masked generation prefix.
    kwargs = {"enable_thinking": False} if "enable_thinking" in (getattr(tokenizer, "chat_template", "") or "") else {}
    return tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=generate, **kwargs)


def extra_body(model: str, raw: str) -> dict[str, Any]:
    body = json.loads(raw or "{}")
    if not isinstance(body, dict):
        raise ValueError("--extra-body-json must be a JSON object")
    if "qwen3" in model.lower():
        body["chat_template_kwargs"] = {"enable_thinking": False, **body.get("chat_template_kwargs", {})}
    return body


def positive_int(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("expected a positive integer")
    return number


class Completion(NamedTuple):
    texts: list[str]
    latency_ms: float
    error: str = ""


async def complete_batch(
    prompts: list[list[dict[str, str]]],
    *,
    base_url: str,
    api_key: str,
    model: str,
    temperature: float,
    max_tokens: int,
    timeout: float,
    concurrency: int,
    extra_body_json: str,
    samples: int = 1,
) -> list[Completion]:
    """Return completions in input order. Queue time is excluded from request latency."""
    endpoint = base_url.rstrip("/") + "/chat/completions"
    headers = {"Authorization": f"Bearer {api_key}"} if api_key else {}
    body = {"model": model, "temperature": temperature, "max_tokens": max_tokens, **extra_body(model, extra_body_json)}
    if samples > 1:
        body["n"] = samples
    sem = asyncio.Semaphore(concurrency)
    async with httpx.AsyncClient(timeout=timeout, trust_env=False) as client:
        async def send(messages: list[dict[str, str]]) -> Completion:
            async with sem:
                start = time.perf_counter()
                try:
                    response = await client.post(endpoint, headers=headers, json={**body, "messages": messages})
                    response.raise_for_status()
                    choices = response.json()["choices"]
                    texts = [(c["message"]["content"] or "").strip() for c in choices]
                    if len(texts) != samples:
                        raise ValueError(f"expected {samples} completions, got {len(texts)}")
                    error = ""
                except (httpx.HTTPError, ValueError, KeyError, TypeError, AttributeError) as exc:
                    texts, error = [], str(exc) or type(exc).__name__
                return Completion(texts, round((time.perf_counter() - start) * 1000, 2), error)

        return await asyncio.gather(*(send(prompt) for prompt in prompts))
