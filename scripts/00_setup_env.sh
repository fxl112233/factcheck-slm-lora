#!/usr/bin/env bash
# One-command environment bootstrap for Linux GPU servers (RTX 3090/4090, V100, A100/A800).
set -euo pipefail

export HF_ENDPOINT="${HF_ENDPOINT:-https://hf-mirror.com}"
export HF_HOME="${HF_HOME:-$PWD/hf_cache}"

echo "[1/4] Checking GPU visibility..."
if command -v nvidia-smi >/dev/null 2>&1; then
  nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
else
  echo "WARNING: nvidia-smi not found (running in CPU mode)."
fi

echo "[2/4] Creating Python virtual environment (.venv)..."
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

echo "[3/4] Installing project + training + vLLM serving dependencies..."
pip install -e ".[train,serve,dev]"

echo "[4/4] Verifying core imports & offline CPU test suite..."
python -c "import torch, transformers, peft, trl; print('torch=', torch.__version__, 'cuda=', torch.cuda.is_available(), 'bf16=', torch.cuda.is_available() and torch.cuda.is_bf16_supported())"
pytest -q

echo ""
echo "Setup complete! Tip: export HF_ENDPOINT=https://hf-mirror.com before downloading Qwen weights."
