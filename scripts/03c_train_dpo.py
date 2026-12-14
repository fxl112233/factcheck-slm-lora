#!/usr/bin/env python3
"""Step 3c (v2.0): Stage-2 Direct Preference Optimization (DPO) Alignment on Hard Boundaries.

Trains a low-LR preference-alignment LoRA adapter on top of the Stage-1 merged SFT weights
using `(prompt, chosen, rejected)` pairs mined strictly from Train/Val brands.

Key engineering features:
1. PEFT DPO with `ref_model=None` uses frozen reference weights. TRL 1.20 copies a pre-wrapped
   adapter into a reference adapter. Older versions can use the frozen base with LoRA disabled.
2. Version-Safe TRL/PEFT/Transformers Compatibility: inspects `DPOConfig` and `DPOTrainer`
   signatures dynamically so the same script runs cleanly on `trl 0.12` through `trl 1.20+`.
3. Structured Telemetry (`dpo_metrics.jsonl` + `dpo_run_meta.json`): tracks `loss`, `eval_loss`,
   `rewards/chosen`, `rewards/rejected`, `rewards/margins`, and `rewards/accuracies`.

Usage:
  python scripts/03c_train_dpo.py --config configs/v2_dpo_align.yaml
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


def _load_jsonl(path: Path) -> list[dict[str, Any]]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


def validate_dpo_rows(rows: list[dict[str, Any]], split_name: str) -> None:
    if not rows:
        raise ValueError(f"DPO split '{split_name}' is empty! Run scripts/03b_mine_dpo_pairs.py first.")
    for idx, r in enumerate(rows):
        if not r.get("prompt_messages") or not r.get("chosen") or not r.get("rejected"):
            raise ValueError(f"DPO row {idx} in '{split_name}' missing prompt_messages/chosen/rejected.")
        if str(r["chosen"]).strip() == str(r["rejected"]).strip():
            raise ValueError(f"DPO row {idx} in '{split_name}' has identical chosen and rejected.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Stage-2 DPO Alignment for Fact-Checking SLM.")
    parser.add_argument("--config", required=True, help="Path to DPO YAML config")
    parser.add_argument("--model-override", default="", help="Override Stage-1 merged SFT model path")
    parser.add_argument("--dry-run", action="store_true", help="Validate config & DPO JSONL without GPU")
    args = parser.parse_args()

    cfg_path = Path(args.config)
    if not cfg_path.is_absolute():
        cfg_path = ROOT / cfg_path
    cfg = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if args.model_override:
        cfg["model_name_or_path"] = args.model_override

    train_path = ROOT / cfg["train_file"] if not Path(cfg["train_file"]).is_absolute() else Path(cfg["train_file"])
    val_path = ROOT / cfg["val_file"] if not Path(cfg["val_file"]).is_absolute() else Path(cfg["val_file"])
    out_dir = ROOT / cfg["output_dir"] if not Path(cfg["output_dir"]).is_absolute() else Path(cfg["output_dir"])

    train_rows = _load_jsonl(train_path)
    val_rows = _load_jsonl(val_path)
    validate_dpo_rows(train_rows, "dpo_train")
    validate_dpo_rows(val_rows, "dpo_val")

    print(
        f"[dpo-config] model={cfg['model_name_or_path']} train_pairs={len(train_rows)} "
        f"val_pairs={len(val_rows)} beta={cfg.get('beta', 0.1)} lr={cfg.get('learning_rate', 2e-5)} out={out_dir}"
    )
    if args.dry_run:
        print("[dry-run] DPO config & preference pair JSONLs validated successfully.")
        return

    import torch
    from datasets import Dataset
    from peft import LoraConfig, get_peft_model, prepare_model_for_kbit_training
    from transformers import AutoModelForCausalLM, AutoTokenizer, BitsAndBytesConfig, TrainerCallback
    from trl import DPOConfig, DPOTrainer

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU not detected! Run Stage-2 DPO on your GPU server.")

    prec = str(cfg.get("precision", "auto")).lower()
    if prec == "auto":
        use_bf16 = torch.cuda.is_bf16_supported()
        use_fp16 = not use_bf16
    elif prec == "bf16":
        use_bf16, use_fp16 = True, False
    else:
        use_bf16, use_fp16 = False, True
    compute_dtype = torch.bfloat16 if use_bf16 else torch.float16
    print(f"[dpo-gpu] device={torch.cuda.get_device_name(0)} bf16={use_bf16} fp16={use_fp16} use_4bit={cfg.get('use_4bit', True)}")

    tokenizer = AutoTokenizer.from_pretrained(cfg["model_name_or_path"], trust_remote_code=True)
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    tokenizer.padding_side = "right"

    def _to_dpo_records(rows: list[dict[str, Any]]) -> list[dict[str, str]]:
        recs: list[dict[str, str]] = []
        for r in rows:
            prompt_str = render_chat(tokenizer, r["prompt_messages"], generate=True)
            recs.append(
                {
                    "prompt": prompt_str,
                    "chosen": str(r["chosen"]).strip(),
                    "rejected": str(r["rejected"]).strip(),
                }
            )
        return recs

    train_ds = Dataset.from_list(_to_dpo_records(train_rows))
    val_ds = Dataset.from_list(_to_dpo_records(val_rows))

    quant_cfg = None
    if cfg.get("use_4bit", True):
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
    if cfg.get("use_4bit", True):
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
    if "use_rslora" in lora_params and cfg.get("use_rslora", True):
        lora_kwargs["use_rslora"] = True
    lora_cfg = LoraConfig(**lora_kwargs)
    model = get_peft_model(model, lora_cfg)
    if use_gc:
        model.gradient_checkpointing_enable(gradient_checkpointing_kwargs={"use_reentrant": False})
        model.enable_input_require_grads()
    model.print_trainable_parameters()

    out_dir.mkdir(parents=True, exist_ok=True)
    metrics_jsonl = out_dir / "dpo_metrics.jsonl"
    run_meta = out_dir / "dpo_run_meta.json"
    metrics_jsonl.unlink(missing_ok=True)
    run_meta.unlink(missing_ok=True)

    class JsonlDpoCallback(TrainerCallback):
        def on_log(self, args, state, control, logs=None, **kwargs):
            if not logs:
                return
            rec = {"step": state.global_step, "epoch": round(float(state.epoch or 0.0), 4), **logs}
            with metrics_jsonl.open("a", encoding="utf-8") as fh:
                fh.write(json.dumps(rec, ensure_ascii=False) + "\n")

    dpo_cfg_params = inspect.signature(DPOConfig.__init__).parameters
    eval_key = "eval_strategy" if "eval_strategy" in dpo_cfg_params else "evaluation_strategy"
    raw_loss_type = cfg.get("loss_type", "sigmoid")
    loss_type_val = list(raw_loss_type) if isinstance(raw_loss_type, list) else str(raw_loss_type)
    raw_dpo_kwargs: dict[str, Any] = {
        "output_dir": str(out_dir),
        "beta": float(cfg.get("beta", 0.1)),
        "loss_type": loss_type_val,
        "max_length": int(cfg.get("max_length", 1536)),
        "max_prompt_length": int(cfg.get("max_prompt_length", 1280)),
        "num_train_epochs": float(cfg.get("num_train_epochs", 2)),
        "per_device_train_batch_size": int(cfg.get("per_device_train_batch_size", 1)),
        "per_device_eval_batch_size": int(cfg.get("per_device_eval_batch_size", 1)),
        "gradient_accumulation_steps": int(cfg.get("gradient_accumulation_steps", 8)),
        "learning_rate": float(cfg.get("learning_rate", 2.0e-5)),
        "weight_decay": float(cfg.get("weight_decay", 0.01)),
        "warmup_ratio": float(cfg.get("warmup_ratio", 0.1)),
        "lr_scheduler_type": str(cfg.get("lr_scheduler_type", "cosine")),
        "max_grad_norm": float(cfg.get("max_grad_norm", 1.0)),
        "bf16": use_bf16,
        "fp16": use_fp16,
        "gradient_checkpointing": use_gc,
        "gradient_checkpointing_kwargs": {"use_reentrant": False},
        "logging_steps": int(cfg.get("logging_steps", 5)),
        eval_key: "steps",
        "eval_steps": int(cfg.get("eval_steps", 20)),
        "save_strategy": "steps",
        "save_steps": int(cfg.get("save_steps", 20)),
        "save_total_limit": 2,
        "load_best_model_at_end": True,
        "metric_for_best_model": "eval_loss",
        "greater_is_better": False,
        "report_to": "none",
        "seed": int(cfg.get("seed", 42)),
        "remove_unused_columns": False,
    }
    if cfg.get("loss_weights") is not None:
        raw_dpo_kwargs["loss_weights"] = [float(w) for w in cfg["loss_weights"]]
    filtered_dpo_kwargs = {k: v for k, v in raw_dpo_kwargs.items() if k in dpo_cfg_params}
    dpo_args = DPOConfig(**filtered_dpo_kwargs)

    trainer_params = inspect.signature(DPOTrainer.__init__).parameters
    trainer_kwargs: dict[str, Any] = {
        "model": model,
        "ref_model": None,
        "args": dpo_args,
        "train_dataset": train_ds,
        "eval_dataset": val_ds,
        "callbacks": [JsonlDpoCallback()],
    }
    if "processing_class" in trainer_params:
        trainer_kwargs["processing_class"] = tokenizer
    elif "tokenizer" in trainer_params:
        trainer_kwargs["tokenizer"] = tokenizer

    trainer = DPOTrainer(**trainer_kwargs)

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
        "train_pairs": len(train_rows),
        "val_pairs": len(val_rows),
        "beta": float(cfg.get("beta", 0.1)),
        "final_eval": final_eval,
    }
    run_meta.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"[dpo-training] {summary}")

    adapter_dir = out_dir / "final_dpo_adapter"
    model.save_pretrained(str(adapter_dir), selected_adapters=["default"])
    tokenizer.save_pretrained(str(adapter_dir))
    print(f"[done] Saved best DPO LoRA adapter to {adapter_dir}")
    print(f"[done] Saved DPO telemetry to {metrics_jsonl}")


if __name__ == "__main__":
    main()
