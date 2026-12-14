#!/usr/bin/env python3
"""Step 4b (v2.0): Serving Quantization Utility (Offline 4-bit AWQ Calibration + Ada/Hopper FP8 Guide).

Two production serving-quantization paths are supported:
1. Native Online FP8 (`QUANTIZATION=fp8` in `scripts/05_serve_vllm.sh`):
   Zero offline calibration needed on Ada Lovelace / Hopper GPUs (RTX 4090 SM89, L40S, H100).
   Cuts 7B weight VRAM from ~15 GiB (BF16) down to ~8.5 GiB (FP8) with near-lossless accuracy.
2. Offline 4-bit AWQ (`python scripts/04b_quantize_awq.py --model-dir ... --output-dir ...`):
   Calibrates activation-aware INT4 weights using ONLY `train_v2.jsonl` prompts (zero test leakage)
   for deployment on 12GB-16GB GPUs (RTX 4070 / T4 / L4). Requires `autoawq` or `llmcompressor`.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def load_calibration_texts(split_path: Path, max_samples: int) -> list[str]:
    rows = [json.loads(ln) for ln in split_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
    texts: list[str] = []
    for r in rows:
        if r.get("sample_type", "factcheck") != "factcheck":
            continue
        msgs = r.get("messages", [])
        if not msgs:
            continue
        joined = "\n".join(f"{m['role']}: {m['content']}" for m in msgs)
        texts.append(joined)
        if len(texts) >= max_samples:
            break
    return texts


def main() -> None:
    parser = argparse.ArgumentParser(description="Calibrate 4-bit AWQ serving weights from train_v2.jsonl.")
    parser.add_argument("--model-dir", default="merged_models/qwen25-7b-factcheck-v2-dpo")
    parser.add_argument("--calib-split", default="data/splits/train_v2.jsonl")
    parser.add_argument("--output-dir", default="merged_models/qwen25-7b-factcheck-v2-awq")
    parser.add_argument("--max-calib-samples", type=int, default=128)
    parser.add_argument("--dry-run", action="store_true", help="Validate calibration corpus without GPU")
    args = parser.parse_args()

    calib_path = ROOT / args.calib_split if not Path(args.calib_split).is_absolute() else Path(args.calib_split)
    calib_texts = load_calibration_texts(calib_path, args.max_calib_samples)
    print(f"[awq] loaded {len(calib_texts)} calibration prompts from {calib_path}")
    print("[tip] On RTX 4090 (SM89) / H100, you can also serve BF16 weights directly in FP8 via:")
    print(f"      MODEL_PATH={args.model_dir} QUANTIZATION=fp8 bash scripts/05_serve_vllm.sh")
    if args.dry_run:
        print("[dry-run] AWQ calibration pipeline validated.")
        return

    try:
        from awq import AutoAWQForCausalLM  # type: ignore
        from transformers import AutoTokenizer
    except ImportError as exc:
        raise SystemExit(
            "autoawq is not installed. Either install `pip install autoawq` for INT4 AWQ, "
            "or use zero-install native FP8 serving on RTX 4090: `QUANTIZATION=fp8 bash scripts/05_serve_vllm.sh`."
        ) from exc

    model_dir = ROOT / args.model_dir if not Path(args.model_dir).is_absolute() else Path(args.model_dir)
    out_dir = ROOT / args.output_dir if not Path(args.output_dir).is_absolute() else Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    quant_config: dict[str, Any] = {
        "zero_point": True,
        "q_group_size": 128,
        "w_bit": 4,
        "version": "GEMM",
    }
    tokenizer = AutoTokenizer.from_pretrained(str(model_dir), trust_remote_code=True)
    model = AutoAWQForCausalLM.from_pretrained(str(model_dir), safetensors=True, trust_remote_code=True)
    model.quantize(tokenizer, quant_config=quant_config, calib_data=calib_texts)
    model.save_quantized(str(out_dir))
    tokenizer.save_pretrained(str(out_dir))
    print(f"[done] Saved 4-bit AWQ quantized model to {out_dir}")


if __name__ == "__main__":
    main()
