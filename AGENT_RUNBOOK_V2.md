# GPU Server Autonomous Execution Runbook — v2.0 Production Post-Training Ablation

> **Audience**: The Antigravity Agent running on the university RTX 4090 GPU server.  
> **Goal**: Execute the complete v2.0 Production-Grade SLM Post-Training & Private Serving ablation (`Base-7B` → `v1-SFT` → `v2-SFT (QLoRA+rsLoRA+NEFTune)` → `v2-SFT (DoRA)` → `v2-SFT+DPO` → `vLLM BF16 vs FP8 Serving`), verify **zero catastrophic forgetting** on the 30-item General Retention benchmark, and push ONLY lightweight JSON/Markdown/JSONL reports under `reports/` back to `origin main`.

---

## Hard Rules (MUST FOLLOW)

1. **NEVER push model weights or checkpoints**: `models/`, `merged_models/`, `outputs/`, `checkpoints/`, `*.safetensors`, `*.bin`, `*.pt` must stay untracked / gitignored.
2. **NEVER fabricate or mock metrics**: every JSON/Markdown artifact under `reports/` must come from real GPU inference/training runs.
3. **ZERO test-set leakage**: `scripts/03b_mine_dpo_pairs.py` MUST ONLY read `train_v2.jsonl` and `val_v2.jsonl` (never `test.jsonl` or `test_ood_hard.jsonl`).
4. **Shared GPU etiquette**: Always inspect `nvidia-smi` first, pick the GPU with the most free VRAM (`export CUDA_VISIBLE_DEVICES=<id>`), pick a free TCP port (e.g., `PORT=8015`), and stop any temporary vLLM process cleanly before starting the next stage.
5. **Reproducible local base weights**: Prefer the already-cached local path `./models/Qwen2.5-7B-Instruct` via `--model-override ./models/Qwen2.5-7B-Instruct` (if present) so zero redundant downloads occur.

---

## Step 0: Sync Repo & Inspect Free GPU / Local Weights

```bash
git pull origin main
nvidia-smi
ls -la models/ merged_models/ 2>/dev/null || true
pytest -v
```

Choose the GPU with maximum free memory (e.g., `export CUDA_VISIBLE_DEVICES=1` or `0`), and set:
```bash
export BASE_MODEL="./models/Qwen2.5-7B-Instruct"  # or "Qwen/Qwen2.5-7B-Instruct" if not cached locally
export PORT=8015
```

---

## Step 1: Stage-0 Baseline on OOD Hard Stress Test + General Retention

Evaluate the raw `Base-7B` model on the new **72-sample unseen-brand hard OOD suite** (`test_ood_hard.jsonl`) and the **30-item General Retention suite**:

```bash
python scripts/02_eval_benchmark.py \
  --hf-model "$BASE_MODEL" \
  --split data/splits/test_ood_hard.jsonl \
  --output reports/v2_base_ood.json

python scripts/02b_eval_general_retention.py \
  --hf-model "$BASE_MODEL" \
  --output reports/v2_base_retention.json
```

*(Optional — run if `merged_models/qwen25-7b-factcheck-sft` from v1 still exists on disk)*:
Evaluate v1's 248-row template-trained SFT model on `test_ood_hard.jsonl` to prove why v1 degrades on real messy multi-brand / Markdown table / unit-equivalence inputs:
```bash
if [ -d "merged_models/qwen25-7b-factcheck-sft" ]; then
  python scripts/02_eval_benchmark.py \
    --hf-model merged_models/qwen25-7b-factcheck-sft \
    --split data/splits/test_ood_hard.jsonl \
    --output reports/v1_sft_ood.json
fi
```

---

## Step 2: Stage-1 SFT — v2 QLoRA+rsLoRA+NEFTune (and DoRA Ablation)

### 2A. Train `v2_qlora_hard.yaml` (611 samples: 9 Train brands + 5 Hard Archetypes + 13% General Replay)
```bash
python scripts/03_train_qlora.py \
  --config configs/v2_qlora_hard.yaml \
  --model-override "$BASE_MODEL"

cp outputs/v2-qlora-hard/training_metrics.jsonl reports/v2_qlora_training_metrics.jsonl
cp outputs/v2-qlora-hard/training_run_meta.json reports/v2_qlora_run_meta.json

# CPU merge (0 MiB GPU VRAM)
python scripts/04_merge_lora.py \
  --base-model "$BASE_MODEL" \
  --adapter-dir outputs/v2-qlora-hard/final_adapter \
  --output-dir merged_models/qwen25-7b-factcheck-v2-sft
```

Evaluate `v2-SFT (QLoRA)` on BOTH `test_ood_hard.jsonl` and `test.jsonl`:
```bash
python scripts/02_eval_benchmark.py \
  --hf-model merged_models/qwen25-7b-factcheck-v2-sft \
  --split data/splits/test_ood_hard.jsonl \
  --output reports/v2_qlora_ood.json

python scripts/02_eval_benchmark.py \
  --hf-model merged_models/qwen25-7b-factcheck-v2-sft \
  --split data/splits/test.jsonl \
  --output reports/v2_qlora_std.json
```

### 2B. Ablation: Train `v2_dora_hard.yaml` (Weight-Decomposed DoRA + rsLoRA + NEFTune)
```bash
python scripts/03_train_qlora.py \
  --config configs/v2_dora_hard.yaml \
  --model-override "$BASE_MODEL"

cp outputs/v2-dora-hard/training_metrics.jsonl reports/v2_dora_training_metrics.jsonl
cp outputs/v2-dora-hard/training_run_meta.json reports/v2_dora_run_meta.json

python scripts/02_eval_benchmark.py \
  --hf-model "$BASE_MODEL" \
  --adapter-dir outputs/v2-dora-hard/final_adapter \
  --split data/splits/test_ood_hard.jsonl \
  --output reports/v2_dora_ood.json
```
> **Fallback Note**: If 4-bit bitsandbytes DoRA fails or is excessively slow on this PEFT version, try `use_4bit: false` only if free VRAM ≥ 28 GiB; otherwise record the exact reason in `reports/V2_GPU_RUN_SUMMARY.md` and proceed with `merged_models/qwen25-7b-factcheck-v2-sft` into Stage 3. If DoRA beats QLoRA on `v2_dora_ood.json`, merge `outputs/v2-dora-hard/final_adapter` into `merged_models/qwen25-7b-factcheck-v2-sft` before Stage 3!

---

## Step 3: Stage-2 On-Policy Hard-Negative Mining → DPO Alignment

1. Run Stage-1 best merged SFT model on **Train + Val splits ONLY** to collect real on-policy mistakes:
```bash
python scripts/02_eval_benchmark.py \
  --hf-model merged_models/qwen25-7b-factcheck-v2-sft \
  --split data/splits/train_v2.jsonl \
  --output outputs/tmp_sft_train_eval.json

python scripts/02_eval_benchmark.py \
  --hf-model merged_models/qwen25-7b-factcheck-v2-sft \
  --split data/splits/val_v2.jsonl \
  --output outputs/tmp_sft_val_eval.json
```

2. Mine combined **On-Policy Mistakes + Hard-Contrastive Pairs** (zero test brand leakage verified):
```bash
python scripts/03b_mine_dpo_pairs.py \
  --from-train-eval outputs/tmp_sft_train_eval.json \
  --from-val-eval outputs/tmp_sft_val_eval.json \
  --out-dir data/splits

cp data/splits/dpo_manifest.json reports/v2_dpo_manifest.json
```

3. Run Stage-2 DPO (`trl.DPOTrainer`, reference-free PEFT DPO):
```bash
python scripts/03c_train_dpo.py \
  --config configs/v2_dpo_align.yaml \
  --model-override merged_models/qwen25-7b-factcheck-v2-sft

cp outputs/v2-dpo-align/dpo_metrics.jsonl reports/v2_dpo_metrics.jsonl
cp outputs/v2-dpo-align/dpo_run_meta.json reports/v2_dpo_run_meta.json

# CPU merge Stage-2 DPO LoRA into Stage-1 SFT weights
python scripts/04_merge_lora.py \
  --base-model merged_models/qwen25-7b-factcheck-v2-sft \
  --adapter-dir outputs/v2-dpo-align/final_dpo_adapter \
  --output-dir merged_models/qwen25-7b-factcheck-v2-dpo
```

4. Evaluate final `v2-SFT+DPO` on **OOD Hard (`N=72`)**, **Standard Test (`N=108`)**, and **General Retention (`N=30`)**:
```bash
python scripts/02_eval_benchmark.py \
  --hf-model merged_models/qwen25-7b-factcheck-v2-dpo \
  --split data/splits/test_ood_hard.jsonl \
  --output reports/v2_dpo_ood.json

python scripts/02_eval_benchmark.py \
  --hf-model merged_models/qwen25-7b-factcheck-v2-dpo \
  --split data/splits/test.jsonl \
  --output reports/v2_dpo_std.json

python scripts/02b_eval_general_retention.py \
  --hf-model merged_models/qwen25-7b-factcheck-v2-dpo \
  --output reports/v2_dpo_retention.json
```

---

## Step 4: Private vLLM Serving Benchmark — BF16 vs Native FP8 (RTX 4090 SM89)

Calculate safe `GPU_MEM_UTIL` from `nvidia-smi` free VRAM (e.g., if free VRAM is ~18–24 GiB on a 48 GiB RTX 4090, use `GPU_MEM_UTIL=0.40` for BF16 and `0.28` for FP8; if dedicated GPU, `0.80`).

### 4A. BF16 vLLM Serving + APC Benchmark
```bash
MODEL_PATH=merged_models/qwen25-7b-factcheck-v2-dpo \
SERVED_NAME=factcheck-7b-v2-bf16 \
PORT=$PORT \
GPU_MEM_UTIL=0.40 \
EXTRA_ARGS="--enforce-eager --max-num-seqs 8" \
bash scripts/05_serve_vllm.sh > outputs/vllm_bf16.log 2>&1 &
VLLM_PID=$!

# Wait until /v1/models responds, record `nvidia-smi` steady-state VRAM, then benchmark:
python scripts/06_bench_vllm.py \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model factcheck-7b-v2-bf16 \
  --concurrency 8 \
  --output reports/v2_vllm_bf16_bench.json

kill "$VLLM_PID" && wait "$VLLM_PID" 2>/dev/null || true
```

### 4B. Native FP8 vLLM Serving + Accuracy & APC Benchmark (Zero-Calibration Ada SM89 FP8)
```bash
MODEL_PATH=merged_models/qwen25-7b-factcheck-v2-dpo \
SERVED_NAME=factcheck-7b-v2-fp8 \
QUANTIZATION=fp8 \
PORT=$PORT \
GPU_MEM_UTIL=0.28 \
EXTRA_ARGS="--enforce-eager --max-num-seqs 8" \
bash scripts/05_serve_vllm.sh > outputs/vllm_fp8.log 2>&1 &
VLLM_PID=$!

# Wait until /v1/models responds, record `nvidia-smi` steady-state VRAM, then run BOTH APC bench + OOD accuracy check:
python scripts/06_bench_vllm.py \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model factcheck-7b-v2-fp8 \
  --concurrency 8 \
  --output reports/v2_vllm_fp8_bench.json

python scripts/02_eval_benchmark.py \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model factcheck-7b-v2-fp8 \
  --split data/splits/test_ood_hard.jsonl \
  --output reports/v2_dpo_fp8_ood.json

kill "$VLLM_PID" && wait "$VLLM_PID" 2>/dev/null || true
```
> **Note**: If vLLM FP8 fails due to shared-VRAM or kernel constraints, record the exact error and try `--quantization fp8` with `KV_CACHE_DTYPE` default or fallback note in `V2_GPU_RUN_SUMMARY.md`.

---

## Step 5: Generate Multi-Stage Ablation Reports & Push Back to GitHub

```bash
# Include every available OOD report in chronological order
python scripts/07_compare_reports.py \
  --title "v2.0 OOD Hard-Stress Ablation (N=72, 3 Unseen Brands, 5 Hard Archetypes)" \
  --reports \
    "Base-7B:reports/v2_base_ood.json" \
    "v2-SFT(QLoRA):reports/v2_qlora_ood.json" \
    "v2-SFT+DPO:reports/v2_dpo_ood.json" \
    "v2-DPO(FP8):reports/v2_dpo_fp8_ood.json" \
  --out reports/v2_ablation_ood.md

# (Add "v1-SFT:reports/v1_sft_ood.json" and "v2-SFT(DoRA):reports/v2_dora_ood.json" into --reports above if generated!)

python scripts/07_compare_reports.py \
  --title "v2.0 Standard Hold-Out Ablation (N=108, 3 Unseen Brands)" \
  --reports \
    "Base-7B:reports/base_eval.json" \
    "v1-SFT:reports/sft_eval.json" \
    "v2-SFT(QLoRA):reports/v2_qlora_std.json" \
    "v2-SFT+DPO:reports/v2_dpo_std.json" \
  --out reports/v2_ablation_standard.md
```

Write `reports/V2_GPU_RUN_SUMMARY.md` containing:
- Hardware & GPU VRAM snapshot (`nvidia-smi`), exact software versions, wall-clock duration & peak VRAM of Stage-1 SFT and Stage-2 DPO
- SFT loss curve summary + DPO `rewards/chosen`, `rewards/rejected`, `rewards/margins` convergence summary
- Full OOD Hard-Stress Ablation table (including per-hard-category breakdown!) & Standard Hold-Out table
- Catastrophic-Forgetting check: `Base-7B` vs `v2-SFT+DPO` on the 30-item General Retention benchmark
- Private vLLM Serving comparison: `BF16` vs `FP8` (steady-state VRAM MiB, APC Prefix Cache Hit Rate %, throughput TPS, and OOD Macro-F1 delta)

Finally, commit ONLY `reports/` (plus any minimal code fix if needed) and push:
```bash
git status
git add reports/
git commit -m "results: add v2.0 RTX 4090 SFT(QLoRA/DoRA)+DPO+FP8 ablation & retention reports"
git push origin main
```
