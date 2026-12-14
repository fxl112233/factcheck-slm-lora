#!/usr/bin/env python3
"""Step 4: Merge LoRA Adapter into Full FP16/BF16 Base Weights for High-Throughput vLLM Serving.

Important engineering note:
NEVER merge a LoRA adapter directly into 4-bit quantized weights (causes precision degradation).
Always reload the base model in FP16/BF16, attach the trained LoRA adapter, call
`merge_and_unload()`, and serialize clean `safetensors` for vLLM / AWQ deployment.

Usage:
  python scripts/04_merge_lora.py \
      --base-model Qwen/Qwen2.5-7B-Instruct \
      --adapter-dir outputs/qwen25-7b-factcheck-qlora-24g/final_adapter \
      --output-dir merged_models/qwen25-7b-factcheck-sft
"""

from __future__ import annotations

import argparse
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description="Merge LoRA adapter cleanly into FP16/BF16 weights.")
    parser.add_argument("--base-model", default="Qwen/Qwen2.5-7B-Instruct")
    parser.add_argument("--adapter-dir", required=True)
    parser.add_argument("--output-dir", default="merged_models/qwen25-7b-factcheck-sft")
    parser.add_argument("--dtype", choices=["auto", "bf16", "fp16"], default="auto")
    args = parser.parse_args()

    import torch
    from peft import PeftModel
    from transformers import AutoModelForCausalLM, AutoTokenizer

    if args.dtype == "bf16":
        torch_dtype = torch.bfloat16
    elif args.dtype == "fp16":
        torch_dtype = torch.float16
    else:
        torch_dtype = torch.bfloat16 if (torch.cuda.is_available() and torch.cuda.is_bf16_supported()) else torch.float16

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    print(f"[merge] Loading base model {args.base_model} in {torch_dtype}...")
    base_model = AutoModelForCausalLM.from_pretrained(
        args.base_model,
        dtype=torch_dtype,
        device_map="cpu",  # CPU merge avoids GPU OOM on 24GB cards!
        trust_remote_code=True,
    )
    tokenizer = AutoTokenizer.from_pretrained(args.adapter_dir, trust_remote_code=True)

    print(f"[merge] Attaching LoRA adapter from {args.adapter_dir} and merging...")
    peft_model = PeftModel.from_pretrained(base_model, args.adapter_dir, device_map={"": "cpu"}, torch_device="cpu")
    merged = peft_model.merge_and_unload()

    print(f"[merge] Saving merged safetensors to {out_dir}...")
    merged.save_pretrained(str(out_dir), safe_serialization=True, max_shard_size="4GB")
    tokenizer.save_pretrained(str(out_dir))
    print(f"[done] Ready for vLLM serving: {out_dir}")


if __name__ == "__main__":
    main()
