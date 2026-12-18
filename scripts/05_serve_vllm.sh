#!/usr/bin/env bash
# Step 5: Launch Private OpenAI-Compatible vLLM Inference Server with Automatic Prefix Caching (APC).
#
# Usage:
#   # Serve merged SFT model on port 8000 (default 24GB/32GB/80GB auto-tuned):
#   MODEL_PATH=merged_models/qwen25-7b-factcheck-sft SERVED_NAME=factcheck-7b-sft bash scripts/05_serve_vllm.sh
#
#   # Or serve Base model with dynamic LoRA hot-swapping (no merge needed!):
#   MODEL_PATH=Qwen/Qwen2.5-7B-Instruct LORA_PATH=outputs/qwen25-7b-factcheck-qlora-24g/final_adapter bash scripts/05_serve_vllm.sh
#   # Serve merged SFT/DPO model in native FP8 on RTX 4090 (SM89) to halve weight VRAM:
#   MODEL_PATH=merged_models/qwen25-7b-factcheck-v2-dpo QUANTIZATION=fp8 bash scripts/05_serve_vllm.sh
set -euo pipefail

MODEL_PATH="${MODEL_PATH:-merged_models/qwen25-7b-factcheck-sft}"
SERVED_NAME="${SERVED_NAME:-factcheck-7b-sft}"
HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"
GPU_MEM_UTIL="${GPU_MEM_UTIL:-0.85}"
MAX_MODEL_LEN="${MAX_MODEL_LEN:-4096}"
DTYPE="${DTYPE:-auto}"
KV_CACHE_DTYPE="${KV_CACHE_DTYPE:-}"
TP_SIZE="${TP_SIZE:-}"
CHUNKED_PREFILL="${CHUNKED_PREFILL:-}"
QUANTIZATION="${QUANTIZATION:-}"
LORA_PATH="${LORA_PATH:-}"
EXTRA_ARGS="${EXTRA_ARGS:-}"

# Auto-detect Volta/Turing GPUs (e.g. V100 / T4, compute capability < 8.0) which lack native bf16
if [[ "$DTYPE" == "auto" ]] && command -v python3 >/dev/null 2>&1; then
  DTYPE="$(python3 -c 'import torch; print("auto" if (torch.cuda.is_available() and torch.cuda.is_bf16_supported()) else "half")' 2>/dev/null || echo "auto")"
fi

CMD=(
  python -m vllm.entrypoints.openai.api_server
  --model "$MODEL_PATH"
  --served-model-name "$SERVED_NAME"
  --host "$HOST"
  --port "$PORT"
  --dtype "$DTYPE"
  --gpu-memory-utilization "$GPU_MEM_UTIL"
  --max-model-len "$MAX_MODEL_LEN"
  --enable-prefix-caching
  --enable-prompt-tokens-details
  --trust-remote-code
)

if [[ -n "$KV_CACHE_DTYPE" ]]; then
  CMD+=(--kv-cache-dtype "$KV_CACHE_DTYPE")
fi
if [[ -n "$TP_SIZE" ]]; then
  CMD+=(--tensor-parallel-size "$TP_SIZE")
fi
case "$CHUNKED_PREFILL" in
  on) CMD+=(--enable-chunked-prefill) ;;
  off) CMD+=(--no-enable-chunked-prefill) ;;
esac
if [[ -n "$QUANTIZATION" ]]; then
  CMD+=(--quantization "$QUANTIZATION")
fi
if [[ -n "$LORA_PATH" ]]; then
  CMD+=(--enable-lora --lora-modules "factcheck-lora=$LORA_PATH" --max-lora-rank 32)
fi
if [[ -n "$EXTRA_ARGS" ]]; then
  # shellcheck disable=SC2206
  CMD+=($EXTRA_ARGS)
fi

echo "Launching private vLLM server: ${CMD[*]}"
exec "${CMD[@]}"
