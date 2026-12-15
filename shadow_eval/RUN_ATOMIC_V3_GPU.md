# v3.0 原子声明拆分（Atomic Claim Decomposition）A/B 消融 GPU 执行手册

> **实验目标**：验证「实体消歧 + 原子声明拆分 + 逐声明精准检索 Top-4 → 段落聚合」能否解决真实长段落直出时 `7B-DoRA+RPO` 的 `Unverifiable` 稀释问题（此前 74.7%），并在 **完全相同的 118 条真实线上父段落（拆解为 383 条原子声明）** 上做 **Before（整段直出）vs After（原子拆分聚合）** 的严格同样本 A/B 对照！

---

## 一、一键执行命令（学校 RTX 4090 服务器）

```bash
cd ~/factcheck-slm-lora
git pull origin main
source .venv/bin/activate
nvidia-smi
export CUDA_VISIBLE_DEVICES=1   # 选择空闲显存最充裕的 GPU
export PORT=8015
mkdir -p shadow_eval/reports_atomic_v3
```

### 1. 用 vLLM `--concurrency 8` 在 383 条原子声明上依次评测 4 个模型（每个模型约 1~2 分钟）

```bash
# (1) Qwen2.5-7B-Instruct Base
MODEL_PATH="./models/Qwen2.5-7B-Instruct" SERVED_NAME=qwen25-7b-base PORT=$PORT GPU_MEM_UTIL=0.45 EXTRA_ARGS="--enforce-eager --max-num-seqs 16" bash scripts/05_serve_vllm.sh > outputs/vllm_atomic_base.log 2>&1 &
PID=$!; sleep 35
python shadow_eval/run_real_shadow_eval.py infer \
  --input shadow_eval/real_atomic_claims_v3.jsonl \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model qwen25-7b-base \
  --concurrency 8 \
  --output shadow_eval/reports_atomic_v3/pred_base7b.json
kill $PID && wait $PID 2>/dev/null || true

# (2) v2.5 7B DoRA+RPO (原生 FP8)
MODEL_PATH="merged_models/qwen25-7b-factcheck-v25-final" SERVED_NAME=factcheck-7b-rpo-fp8 QUANTIZATION=fp8 PORT=$PORT GPU_MEM_UTIL=0.35 EXTRA_ARGS="--enforce-eager --max-num-seqs 16" bash scripts/05_serve_vllm.sh > outputs/vllm_atomic_rpo.log 2>&1 &
PID=$!; sleep 35
python shadow_eval/run_real_shadow_eval.py infer \
  --input shadow_eval/real_atomic_claims_v3.jsonl \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model factcheck-7b-rpo-fp8 \
  --concurrency 8 \
  --output shadow_eval/reports_atomic_v3/pred_7b_rpo.json
kill $PID && wait $PID 2>/dev/null || true

# (3) v2.5 7B SFT-on-Mistakes（若磁盘有合并模型或 adapter，任选 vLLM 或 --hf-model）
python shadow_eval/run_real_shadow_eval.py infer \
  --input shadow_eval/real_atomic_claims_v3.jsonl \
  --hf-model merged_models/qwen25-7b-factcheck-v25-stage1 \
  --adapter-dir outputs/v25-bf16-sft-mistakes-7b/final_adapter \
  --output shadow_eval/reports_atomic_v3/pred_7b_sft_mistakes.json

# (4) Qwen3-14B Zero-Shot (原生 FP8，务必加 --no-think)
MODEL_PATH="./models/Qwen3-14B" SERVED_NAME=qwen3-14b-fp8 QUANTIZATION=fp8 PORT=$PORT GPU_MEM_UTIL=0.45 EXTRA_ARGS="--enforce-eager --max-num-seqs 16" bash scripts/05_serve_vllm.sh > outputs/vllm_atomic_14b.log 2>&1 &
PID=$!; sleep 45
python shadow_eval/run_real_shadow_eval.py infer \
  --input shadow_eval/real_atomic_claims_v3.jsonl \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model qwen3-14b-fp8 \
  --concurrency 8 \
  --no-think \
  --output shadow_eval/reports_atomic_v3/pred_qwen3_14b.json
kill $PID && wait $PID 2>/dev/null || true
```

### 2. 运行同样本 Before（整段）vs After（原子拆分聚合）A/B 消融统计并推回 GitHub

```bash
python shadow_eval/run_atomic_ablation.py \
  --atomic-jsonl shadow_eval/real_atomic_claims_v3.jsonl \
  --parent-jsonl shadow_eval/real_shadow_eval_400.jsonl \
  --atomic-preds \
    "Base-7B:shadow_eval/reports_atomic_v3/pred_base7b.json" \
    "7B-DoRA+RPO:shadow_eval/reports_atomic_v3/pred_7b_rpo.json" \
    "7B-SFT-Mistakes:shadow_eval/reports_atomic_v3/pred_7b_sft_mistakes.json" \
    "Qwen3-14B:shadow_eval/reports_atomic_v3/pred_qwen3_14b.json" \
  --whole-preds \
    "Base-7B:shadow_eval/reports/pred_base7b.json" \
    "7B-DoRA+RPO:shadow_eval/reports/pred_7b_rpo.json" \
    "7B-SFT-Mistakes:shadow_eval/reports/pred_7b_sft_mistakes.json" \
    "Qwen3-14B:shadow_eval/reports/pred_qwen3_14b.json" \
  --out-dir shadow_eval/reports_atomic_v3 \
  --top-review 50

git add shadow_eval/reports_atomic_v3/
git commit -m "results(atomic-v3): add 383-claim / 118-passage atomic decomposition A/B ablation reports"
git push origin main
```
