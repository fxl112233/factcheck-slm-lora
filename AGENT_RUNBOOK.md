# Autonomous Execution Runbook for University GPU Server Agent

> This runbook defines the end-to-end execution contract between the **Architect Agent (Windows workstation)** and the **GPU Execution Agent (University Linux GPU Server)** synchronized over Git (`fxl112233/factcheck-slm-lora`).

---

## 0. Hard Invariants (MUST OBEY)

1. **NEVER fabricate or mock numbers** for final reports (`reports/base_eval.json`, `reports/sft_eval.json`, `reports/comparison.md`, `reports/vllm_bench.json`). Every metric MUST come from real GPU inference on `data/splits/test.jsonl` (108 samples across 3 strictly unseen hold-out brands).
2. **NEVER train on `val.jsonl` or `test.jsonl`**. Do NOT modify `data/splits/test.jsonl` or `data/splits/val.jsonl`.
3. **NEVER commit model weights, checkpoints, caches, or API keys** (`models/`, `merged_models/`, `outputs/`, `hf_cache/`, `*.safetensors`, `*.bin`, `.env` are gitignored). Only commit lightweight text/JSON reports under `reports/` (plus optional config adjustments if needed for the server's GPU).
4. **Git Author Identity**: before pushing results, verify `git config user.name` and `git config user.email` (or use local repo config `fxl112233` / `2120383636@qq.com`).

---

## 1. Execution Pipeline (Step-by-Step)

### Phase 1: Hardware Probe & Environment Setup
1. Run `nvidia-smi` and `df -h .` to record GPU model, VRAM, CUDA version, and free disk space (needs ≥ 40GB).
2. Pick the matching YAML config:
   - Single **24GB GPU** (RTX 3090 / 4090 / L4) → `configs/qwen25_7b_qlora_24g.yaml`
   - Single **32GB V100** (Volta, no native bf16) → `configs/qwen25_7b_v100_32g.yaml`
   - Single **40GB / 80GB A100 / A800 / H800** → `configs/qwen25_7b_lora_a100.yaml`
   - If the server has **16GB VRAM** (e.g. T4/V100-16G): copy `qwen25_7b_qlora_24g.yaml`, set `per_device_train_batch_size: 1`, `gradient_accumulation_steps: 16`, `max_seq_len: 1024`, and `precision: fp16` (if Volta/Turing).
3. Run environment setup:
   ```bash
   export HF_ENDPOINT=https://hf-mirror.com
   bash scripts/00_setup_env.sh
   source .venv/bin/activate
   ```
   - If `Qwen/Qwen2.5-7B-Instruct` download via `hf-mirror.com` is slow or fails, fall back to ModelScope:
     ```bash
     pip install -q modelscope
     modelscope download --model Qwen/Qwen2.5-7B-Instruct --local_dir ./models/Qwen2.5-7B-Instruct
     ```
     Then pass `--model-override ./models/Qwen2.5-7B-Instruct` to training, `--hf-model ./models/Qwen2.5-7B-Instruct` to base eval, and `--base-model ./models/Qwen2.5-7B-Instruct` to merge!

### Phase 2: Optional Teacher Dataset Expansion (Only if user provides an API Key)
- If the user provides a Teacher API key (`DEEPSEEK_API_KEY` or SiliconFlow key), run `scripts/01_generate_dataset.py --teacher-base-url ... --teacher-api-key ... --paraphrase-multiplier 3` to expand ONLY `data/splits/train.jsonl` (keep `val.jsonl` and `test.jsonl` untouched).
- If no Teacher API key is provided, proceed directly with the clean pre-generated `data/splits/` (248 train / 36 val / 108 unseen test).

### Phase 3: Baseline Evaluation (BEFORE Fine-Tuning)
Run base `Qwen/Qwen2.5-7B-Instruct` on `data/splits/test.jsonl`:
```bash
python scripts/02_eval_benchmark.py \
  --hf-model "$BASE_MODEL" \
  --split data/splits/test.jsonl \
  --output reports/base_eval.json
```
*(Or serve the Base model temporarily via vLLM and pass `--base-url http://127.0.0.1:8000/v1` for faster evaluation — either is valid as long as temperature=0.0 and exact same prompt format!)*

### Phase 4: QLoRA / LoRA Supervised Fine-Tuning
```bash
python scripts/03_train_qlora.py --config "$SELECTED_CONFIG" --model-override "$BASE_MODEL"
```
- **OOM Recovery Rule**: if CUDA OOM occurs, retry with `per_device_train_batch_size: 1`, `gradient_accumulation_steps: 16`, `max_seq_len: 1280`.
- **Convergence Check**: inspect `outputs/.../training_metrics.jsonl` after training:
  - Copy it to `reports/training_metrics.jsonl`.
  - Verify `train_loss` decreased cleanly and `eval_loss` did not explode/diverge. If `eval_loss` increased strongly after epoch 2 (overfitting) or `sycophancy_rate` remained high, tune epochs (`2` vs `4`) or `learning_rate` (`1e-4` vs `2e-4`), re-run, and note the ablation in `reports/GPU_RUN_SUMMARY.md`!

### Phase 5: Merge LoRA Weights on CPU (Safe FP16/BF16)
```bash
python scripts/04_merge_lora.py \
  --base-model "$BASE_MODEL" \
  --adapter-dir "$OUTPUT_DIR/final_adapter" \
  --output-dir merged_models/qwen25-7b-factcheck-sft
```

### Phase 6: Private vLLM Deployment + SFT Eval + APC Benchmark
1. Start private vLLM server in background (logging to `/tmp/vllm_sft.log`):
   ```bash
   MODEL_PATH=merged_models/qwen25-7b-factcheck-sft \
   SERVED_NAME=factcheck-7b-sft \
   PORT=8000 \
   bash scripts/05_serve_vllm.sh > /tmp/vllm_sft.log 2>&1 &
   ```
   - Wait until `curl -sf http://127.0.0.1:8000/health` returns 200.
   - **V100 fallback**: if CUDA graph capture fails on V100, restart with `DTYPE=half EXTRA_ARGS="--enforce-eager"`.
2. Run SFT evaluation on the exact same `data/splits/test.jsonl`:
   ```bash
   python scripts/02_eval_benchmark.py \
     --base-url http://127.0.0.1:8000/v1 \
     --model factcheck-7b-sft \
     --split data/splits/test.jsonl \
     --output reports/sft_eval.json
   ```
3. Run Cold vs Brand-Clustered Warm APC throughput & latency benchmark:
   ```bash
   python scripts/06_bench_vllm.py \
     --base-url http://127.0.0.1:8000/v1 \
     --model factcheck-7b-sft \
     --concurrency 4 \
     --num-requests 32 \
     --output reports/vllm_bench.json
   ```
4. Generate side-by-side comparison report:
   ```bash
   python scripts/07_compare_reports.py \
     --base reports/base_eval.json \
     --sft reports/sft_eval.json \
     --out reports/comparison.md
   ```
5. Stop the temporary background vLLM process (unless user wants it left running).

### Phase 7: Write `reports/GPU_RUN_SUMMARY.md` & Push to Git
Create `reports/GPU_RUN_SUMMARY.md` containing:
- Server GPU model, VRAM used during training & vLLM serving, total training duration (minutes), exact config YAML used;
- Training curve summary (initial/final `train_loss`, best `eval_loss`, max `grad_norm`, any anomalies/fixes);
- Full Base vs SFT table copied from `reports/comparison.md` + 2–3 concrete before/after error-case examples from `base_eval.json` vs `sft_eval.json` (where Base fell for sycophancy/expired ID and SFT caught it!);
- vLLM serving metrics from `reports/vllm_bench.json` (Cold vs Warm P50/P95 latency, output TPS, RPS, APC prefix cache hit rate);
- Any issues encountered and resolved.

Then verify `git status` shows ONLY clean lightweight files (no weights/keys), commit, and push:
```bash
git add reports/
git commit -m "results(gpu): add real QLoRA SFT training metrics, Base vs SFT eval & vLLM APC benchmark"
git push origin main
```
