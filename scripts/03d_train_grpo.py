#!/usr/bin/env python3
"""Step 3d: Train a fresh GRPO LoRA on the base model or in-memory merged SFT weights."""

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
from factcheck_slm.rlvr_rewards import build_reward_funcs
from factcheck_slm.schema import VALID_ERROR_TYPES, VALID_VERDICTS, format_chat_messages


def load_train_rows(cfg: dict[str, Any]) -> list[dict[str, Any]]:
    path = (ROOT / cfg["train_file"]).resolve()
    if path.name.startswith(("val", "test", "ext_")):
        raise ValueError(f"GRPO requires a training split: {path}")
    factors = cfg.get("oversample_categories") or {}
    if not isinstance(factors, dict) or any(type(n) is not int or n < 1 for n in factors.values()):
        raise ValueError("oversample_categories must map categories to positive integer multipliers")
    rows = []
    with path.open(encoding="utf-8") as stream:
        for idx, line in enumerate(stream, 1):
            if not line.strip():
                continue
            row = json.loads(line)
            if row.get("sample_type") != "factcheck":
                continue
            if row.get("split_group", "train") != "train":
                raise ValueError(f"Non-training row at {path}:{idx}")
            fields = ("brand_name", "truth_base", "claim", "gold_evidence_id")
            if any(not isinstance(row.get(key), str) or not row[key].strip() for key in fields):
                raise ValueError(f"Missing fact-check prompt or evidence at {path}:{idx}")
            if row.get("gold_verdict") not in VALID_VERDICTS or row.get("gold_error_type") not in VALID_ERROR_TYPES:
                raise ValueError(f"Invalid gold label at {path}:{idx}")
            rows.extend([row] * factors.get(row.get("hard_category"), 1))
    if not rows:
        raise ValueError(f"No training fact-check rows in {path}")
    limit = int(cfg.get("max_train_samples") or 0)
    return rows[:limit] if limit > 0 else rows


def build_records(rows: list[dict[str, Any]], tokenizer: Any, prompt_mode: str) -> list[dict[str, str]]:
    records = []
    for row in rows:
        messages = format_chat_messages(
            brand_name=row["brand_name"], truth_base=row["truth_base"], claim=row["claim"],
            system_prompt_mode=prompt_mode,
        )
        records.append({
            "prompt": render_chat(tokenizer, messages, generate=True),
            "gold_verdict": row["gold_verdict"],
            "gold_evidence_id": row["gold_evidence_id"],
            "gold_error_type": row["gold_error_type"],
            "hard_category": row.get("hard_category", "standard_single_claim"),
        })
    return records


def grpo_kwargs(cfg: dict[str, Any]) -> dict[str, Any]:
    options = {
        "loss_type": "grpo", "scale_rewards": "group", "beta": 0.04, "epsilon": 0.2,
        "epsilon_high": None, "mask_truncated_completions": False,
        "num_generations": 8, "num_iterations": 1, "max_completion_length": 288,
        "temperature": 0.9, "top_p": 1.0,
        "per_device_train_batch_size": 8, "gradient_accumulation_steps": 4,
        "learning_rate": 1.5e-5, "warmup_ratio": 0.05, "lr_scheduler_type": "cosine",
        "max_grad_norm": 1.0, "num_train_epochs": 1, "max_steps": -1,
        "reward_weights": None, "logging_steps": 1, "save_steps": 50, "save_total_limit": 1, "seed": 42,
    }
    options.update({key: cfg[key] for key in options if key in cfg})
    options["learning_rate"] = float(options["learning_rate"])
    if options["loss_type"] not in ("grpo", "dr_grpo", "dapo", "bnpo"):
        raise ValueError(f"Invalid loss_type: {options['loss_type']}")
    if options["scale_rewards"] not in ("group", "batch", "none"):
        raise ValueError(f"Invalid scale_rewards: {options['scale_rewards']}")
    if options["reward_weights"] is not None:
        if len(options["reward_weights"]) != len(build_reward_funcs()):
            raise ValueError("Expected one reward_weights entry per reward function")
        options["reward_weights"] = [float(w) for w in options["reward_weights"]]
    return {
        **options,
        "output_dir": str(ROOT / cfg["output_dir"]),
        "use_vllm": False,
        "gradient_checkpointing": True,
        "gradient_checkpointing_kwargs": {"use_reentrant": False},
        "remove_unused_columns": False,
        "report_to": "none",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="GRPO alignment with verifiable fact-check rewards.")
    parser.add_argument("--config", required=True)
    parser.add_argument("--model-override", default="")
    parser.add_argument("--init-adapter", default="", help="Merge this PEFT adapter before training")
    parser.add_argument("--dry-run", action="store_true", help="Validate training config and data without GPU")
    args = parser.parse_args()

    cfg = yaml.safe_load((ROOT / args.config).read_text(encoding="utf-8"))
    if args.model_override:
        cfg["model_name_or_path"] = args.model_override
    if args.init_adapter:
        cfg["init_adapter_dir"] = args.init_adapter
    model_name = cfg["model_name_or_path"]
    init_adapter = cfg.get("init_adapter_dir")
    prompt_mode = cfg.get("system_prompt_mode", "cot")
    if prompt_mode not in ("standard", "cot"):
        raise ValueError(f"Unknown system_prompt_mode: {prompt_mode}")
    rows = load_train_rows(cfg)
    options = grpo_kwargs(cfg)
    out_dir = Path(options["output_dir"])
    print(
        f"[grpo-config] model={model_name} init_adapter={init_adapter} train_prompts={len(rows)} "
        f"mode={prompt_mode} loss_type={options['loss_type']} scale_rewards={options['scale_rewards']} out={out_dir}"
    )
    if args.dry_run:
        print("[dry-run] GRPO config & training rows validated successfully.")
        return

    import torch
    from datasets import Dataset
    from peft import LoraConfig, PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer, TrainerCallback
    from trl import GRPOConfig, GRPOTrainer

    if not torch.cuda.is_available():
        raise RuntimeError("CUDA GPU not detected! Run GRPO on your GPU server.")
    bf16 = torch.cuda.is_bf16_supported()
    options.update(bf16=bf16, fp16=not bf16)
    params = inspect.signature(GRPOConfig.__init__).parameters
    training_args = GRPOConfig(**{k: v for k, v in options.items() if k in params})

    tokenizer = AutoTokenizer.from_pretrained(model_name, trust_remote_code=True)
    tokenizer.padding_side = "left"
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    train_ds = Dataset.from_list(build_records(rows, tokenizer, prompt_mode))
    model = AutoModelForCausalLM.from_pretrained(
        model_name, dtype=torch.bfloat16 if bf16 else torch.float16,
        device_map={"": training_args.device}, trust_remote_code=True,
    )
    if init_adapter:
        model = PeftModel.from_pretrained(model, str(ROOT / init_adapter)).merge_and_unload()

    # TRL attaches the new adapter and disables it to score the frozen reference policy.
    lora = LoraConfig(
        r=int(cfg.get("lora_r", 16)),
        lora_alpha=int(cfg.get("lora_alpha", 32)),
        lora_dropout=float(cfg.get("lora_dropout", 0.0)),
        use_rslora=bool(cfg.get("use_rslora", True)),
        target_modules=cfg.get("lora_target_modules", ["q_proj", "k_proj", "v_proj", "o_proj"]),
        bias="none", task_type="CAUSAL_LM",
    )
    out_dir.mkdir(parents=True, exist_ok=True)
    metrics_jsonl = out_dir / "grpo_metrics.jsonl"
    run_meta = out_dir / "grpo_run_meta.json"

    class JsonlGrpoCallback(TrainerCallback):
        def on_log(self, args, state, control, logs=None, **kwargs):
            if logs and state.is_world_process_zero:
                rec = {"step": state.global_step, "epoch": round(float(state.epoch or 0.0), 4), **logs}
                with metrics_jsonl.open("a", encoding="utf-8") as stream:
                    stream.write(json.dumps(rec, ensure_ascii=False) + "\n")

    trainer = GRPOTrainer(
        model=model, args=training_args, train_dataset=train_ds, processing_class=tokenizer,
        reward_funcs=build_reward_funcs(prompt_mode), peft_config=lora, callbacks=[JsonlGrpoCallback()],
    )
    if trainer.is_world_process_zero():
        metrics_jsonl.unlink(missing_ok=True)
        run_meta.unlink(missing_ok=True)
    torch.cuda.synchronize()
    torch.cuda.reset_peak_memory_stats()
    started = time.perf_counter()
    trainer.train()
    torch.cuda.synchronize()
    if trainer.is_world_process_zero():
        summary = {
            "training_seconds": round(time.perf_counter() - started, 3),
            "peak_gpu_memory_mib": round(torch.cuda.max_memory_allocated() / 2**20, 2),
            "train_prompts": len(rows),
            "config": cfg,
        }
        adapter_dir = out_dir / "final_grpo_adapter"
        trainer.model.save_pretrained(str(adapter_dir), selected_adapters=["default"])
        tokenizer.save_pretrained(str(adapter_dir))
        run_meta.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"[done] Saved GRPO adapter to {adapter_dir} and telemetry to {out_dir}")


if __name__ == "__main__":
    main()
