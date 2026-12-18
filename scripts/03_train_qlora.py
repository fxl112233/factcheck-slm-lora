#!/usr/bin/env python3
"""Step 3: Production QLoRA / LoRA Supervised Fine-Tuning with Assistant-Only Loss Masking.

Key engineering highlights:
1. Assistant-Only Completion Loss Masking (`labels = -100` for system + user prompt tokens):
   prevents wasting LoRA capacity memorizing brand truth-base text and focuses 100% of gradient
   updates on strict JSON verdicts, anti-sycophancy reasoning, and evidence citation accuracy.
2. Automatic GPU Precision Detection: uses `bf16` on Ampere/Ada/Hopper (3090/4090/A100) and
   automatically switches to `fp16` on Volta/Turing (V100/T4) when `precision: auto`.
3. Structured JSONL Telemetry (`training_metrics.jsonl`): logs `train_loss`, `eval_loss`,
   `grad_norm`, and `learning_rate` at every step for post-mortem diagnosis of spikes/overfitting.

Usage:
  export HF_ENDPOINT=https://hf-mirror.com
  python scripts/03_train_qlora.py --config configs/qwen25_7b_qlora_24g.yaml
"""

from __future__ import annotations

import argparse
import inspect
import json
import sys
import time
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


from factcheck_slm.chat import render_chat
from factcheck_slm.schema import SYSTEM_PROMPT, SYSTEM_PROMPT_COT


def load_config(config_path: Path) -> dict[str, Any]:
    return yaml.safe_load(config_path.read_text(encoding="utf-8"))


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def _set_prompt_mode(rows: list[dict[str, Any]], mode: str) -> None:
    if mode not in ("standard", "cot"):
        raise ValueError(f"Unknown system_prompt_mode: {mode}")
    for row in rows:
        if row.get("sample_type", "factcheck") == "factcheck":
            system = row["messages"][0]
            if system["role"] == "system":
                system["content"] = SYSTEM_PROMPT_COT if mode == "cot" else SYSTEM_PROMPT


def build_masked_example(tokenizer: Any, messages: list[dict[str, str]], *, max_seq_len: int, assistant_only: bool) -> dict[str, list[int]]:
    """Tokenize ChatML messages and mask prompt tokens with `-100` when `assistant_only=True`."""
    prompt_msgs = [m for m in messages if m["role"] != "assistant"]
    full_text = render_chat(tokenizer, messages, generate=False)
    prompt_text = render_chat(tokenizer, prompt_msgs, generate=True)

    full_ids = tokenizer(full_text, truncation=True, max_length=max_seq_len, add_special_tokens=False)["input_ids"]
    prompt_ids = tokenizer(prompt_text, truncation=True, max_length=max_seq_len, add_special_tokens=False)["input_ids"]

    if assistant_only:
        mask_len = min(len(prompt_ids), len(full_ids))
        labels = [-100] * mask_len + full_ids[mask_len:]
    else:
        labels = list(full_ids)

    return {
        "input_ids": full_ids,
        "attention_mask": [1] * len(full_ids),
        "labels": labels,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Train Fact-Checking SLM with QLoRA / LoRA.")
    parser.add_argument("--config", required=True, help="Path to YAML training config")
    parser.add_argument("--model-override", default="", help="Optional local path or HF repo override")
    parser.add_argument("--dry-run", action="store_true", help="Validate config & data paths without loading GPU")
    args = parser.parse_args()

    cfg_path = Path(args.config)
    if not cfg_path.is_absolute():
        cfg_path = ROOT / cfg_path
    cfg = load_config(cfg_path)
    if args.model_override:
        cfg["model_name_or_path"] = args.model_override

    train_path = ROOT / cfg["train_file"] if not Path(cfg["train_file"]).is_absolute() else Path(cfg["train_file"])
    val_path = ROOT / cfg["val_file"] if not Path(cfg["val_file"]).is_absolute() else Path(cfg["val_file"])
    out_dir = ROOT / cfg["output_dir"] if not Path(cfg["output_dir"]).is_absolute() else Path(cfg["output_dir"])

    train_rows = _load_jsonl(train_path)
    val_rows = _load_jsonl(val_path)
    # Legacy configs use the original messages verbatim, including any custom system text.
    if "system_prompt_mode" in cfg:
        for rows in (train_rows, val_rows):
            _set_prompt_mode(rows, cfg["system_prompt_mode"])
    print(
        f"[config] model={cfg['model_name_or_path']} train={len(train_rows)} val={len(val_rows)} "
        f"out={out_dir} use_4bit={cfg.get('use_4bit', False)} use_dora={cfg.get('use_dora', False)} "
        f"use_rslora={cfg.get('use_rslora', False)} neftune={cfg.get('neftune_noise_alpha', 0.0)}"
    )
    if args.dry_run:
        print("[dry-run] Config & JSONL datasets validated successfully.")
        return

    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import (
        AutoModelForCausalLM,
        AutoTokenizer,
        BitsAndBytesConfig,
        Trainer,
        TrainerCallback,
        TrainingArguments,
    )

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU not detected! Run this script on your GPU server.")

    prec = str(cfg.get("precision", "auto")).lower()
    if prec == "auto":
        use_bf16 = torch.cuda.is_bf16_supported()
        use_fp16 = not use_bf16
    elif prec == "bf16":
        use_bf16, use_fp16 = True, False
    else:
        use_bf16, use_fp16 = False, True
    compute_dtype = torch.bfloat16 if use_bf16 else torch.float16
    print(f"[gpu] device={torch.cuda.get_device_name(0)} bf16={use_bf16} fp16={use_fp16} use_4bit={cfg.get('use_4bit', False)}")

    tokenizer = AutoTokenizer.from_pretrained(cfg["model_name_or_path"], trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    max_len = int(cfg.get("max_seq_len", 1536))
    asst_only = bool(cfg.get("assistant_only_loss", True))

    train_enc = [build_masked_example(tokenizer, r["messages"], max_seq_len=max_len, assistant_only=asst_only) for r in train_rows]
    val_enc = [build_masked_example(tokenizer, r["messages"], max_seq_len=max_len, assistant_only=asst_only) for r in val_rows]
    train_ds = Dataset.from_list(train_enc)
    val_ds = Dataset.from_list(val_enc)

    quant_cfg = None
    if cfg.get("use_4bit", False):
        quant_cfg = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type=cfg.get("bnb_4bit_quant_type", "nf4"),
            bnb_4bit_use_double_quant=bool(cfg.get("bnb_4bit_use_double_quant", True)),
            bnb_4bit_compute_dtype=compute_dtype,
        )

    model = AutoModelForCausalLM.from_pretrained(
        cfg["model_name_or_path"],
        **({"quantization_config": quant_cfg} if quant_cfg is not None else {}),
        dtype=compute_dtype,
        device_map={"": 0} if torch.cuda.device_count() == 1 else "auto",
        trust_remote_code=True,
    )
    model.config.use_cache = False

    use_gc = bool(cfg.get("gradient_checkpointing", True))
    if cfg.get("use_4bit", False):
        model = prepare_model_for_kbit_training(
            model,
            use_gradient_checkpointing=use_gc,
            gradient_checkpointing_kwargs={"use_reentrant": False},
        )

    lora_params = inspect.signature(LoraConfig.__init__).parameters
    lora_kwargs: dict[str, Any] = {
        "r": int(cfg.get("lora_r", 16)),
        "lora_alpha": int(cfg.get("lora_alpha", 32)),
        "lora_dropout": float(cfg.get("lora_dropout", 0.05)),
        "target_modules": list(cfg.get("lora_target_modules", ["q_proj", "k_proj", "v_proj", "o_proj"])),
        "bias": "none",
        "task_type": "CAUSAL_LM",
    }
    if "use_dora" in lora_params and cfg.get("use_dora", False):
        lora_kwargs["use_dora"] = True
    if "use_rslora" in lora_params and cfg.get("use_rslora", False):
        lora_kwargs["use_rslora"] = True
    lora_cfg = LoraConfig(**lora_kwargs)
    model = get_peft_model(model, lora_cfg)
    if use_gc:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()
    model.print_trainable_parameters()

    out_dir.mkdir(parents=True, exist_ok=True)
    metrics_jsonl = out_dir / "training_metrics.jsonl"

    class JsonlMetricsCallback(TrainerCallback):
        def on_log(self, args, state, control, logs=None, **kwargs):
            if not logs:
                return
            rec = {"step": state.global_step, "epoch": round(float(state.epoch or 0.0), 4), **logs}
            with metrics_jsonl.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    def _collate_fn(features: list[dict[str, list[int]]]) -> dict[str, torch.Tensor]:
        max_l = max(len(f["input_ids"]) for f in features)
        pad_id = tokenizer.pad_token_id
        input_ids, attn_mask, labels = [], [], []
        for f in features:
            pad_len = max_l - len(f["input_ids"])
            input_ids.append(f["input_ids"] + [pad_id] * pad_len)
            attn_mask.append(f["attention_mask"] + [0] * pad_len)
            labels.append(f["labels"] + [-100] * pad_len)
        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attn_mask, dtype=torch.long),
            "labels": torch.tensor(labels, dtype=torch.long),
        }

    ta_params = inspect.signature(TrainingArguments.__init__).parameters
    eval_key = "eval_strategy" if "eval_strategy" in ta_params else "evaluation_strategy"
    t_kwargs: dict[str, Any] = {
        "output_dir": str(out_dir),
        "num_train_epochs": float(cfg.get("num_train_epochs", 3)),
        "per_device_train_batch_size": int(cfg.get("per_device_train_batch_size", 2)),
        "per_device_eval_batch_size": int(cfg.get("per_device_eval_batch_size", 2)),
        "gradient_accumulation_steps": int(cfg.get("gradient_accumulation_steps", 8)),
        "learning_rate": float(cfg.get("learning_rate", 1.5e-4)),
        "weight_decay": float(cfg.get("weight_decay", 0.01)),
        "warmup_ratio": float(cfg.get("warmup_ratio", 0.08)),
        "lr_scheduler_type": str(cfg.get("lr_scheduler_type", "cosine")),
        "max_grad_norm": float(cfg.get("max_grad_norm", 1.0)),
        "bf16": use_bf16,
        "fp16": use_fp16,
        "logging_steps": int(cfg.get("logging_steps", 5)),
        eval_key: "steps",
        "eval_steps": int(cfg.get("eval_steps", 20)),
        "save_strategy": "steps",
        "save_steps": int(cfg.get("save_steps", 20)),
        "save_total_limit": int(cfg.get("save_total_limit", 2)),
        "load_best_model_at_end": True,
        "metric_for_best_model": "eval_loss",
        "greater_is_better": False,
        "report_to": "none",
        "seed": int(cfg.get("seed", 42)),
        "remove_unused_columns": False,
    }
    neftune_alpha = float(cfg.get("neftune_noise_alpha", 0.0) or 0.0)
    if neftune_alpha > 0 and "neftune_noise_alpha" in ta_params:
        t_kwargs["neftune_noise_alpha"] = neftune_alpha
    training_args = TrainingArguments(**t_kwargs)

    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        data_collator=_collate_fn,
        callbacks=[JsonlMetricsCallback()],
    )
    run_meta = out_dir / "training_run_meta.json"
    metrics_jsonl.unlink(missing_ok=True)
    run_meta.unlink(missing_ok=True)
    devices = range(torch.cuda.device_count())
    for device in devices:
        torch.cuda.synchronize(device)
        torch.cuda.reset_peak_memory_stats(device)
    started = time.perf_counter()
    trainer.train()
    final_eval = trainer.evaluate()
    for device in devices:
        torch.cuda.synchronize(device)
    summary = {
        "training_seconds": round(time.perf_counter() - started, 3),
        "peak_gpu_memory_mib": round(max(torch.cuda.max_memory_allocated(device) for device in devices) / 2**20, 2),
        "train_samples": len(train_rows),
        "val_samples": len(val_rows),
        "use_4bit": bool(cfg.get("use_4bit", False)),
        "use_dora": bool(cfg.get("use_dora", False)),
        "use_rslora": bool(cfg.get("use_rslora", False)),
        "neftune_noise_alpha": neftune_alpha,
        "final_eval": final_eval,
    }
    run_meta.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[training] {summary}")

    adapter_dir = out_dir / "final_adapter"
    model.save_pretrained(str(adapter_dir))
    tokenizer.save_pretrained(str(adapter_dir))
    print(f"[done] Saved best LoRA adapter to {adapter_dir}")
    print(f"[done] Saved training telemetry to {metrics_jsonl}")


if __name__ == "__main__":
    main()
