# 学校 RTX 4090 服务器真实语料影子评测执行指南（297 条多渠道公开品牌回复）

本目录包含基于 5 个品牌、5 大 AI 渠道（百度 / 千问 / 元宝 / 豆包 / DeepSeek）真实回复裁剪与检索 Top-5 证据打包好的 **`real_shadow_eval_400.jsonl`**（297 条，含 73 条真实 Markdown 对比表格 + 224 条产品参数段落），以及独立推理与三模型对比脚本 **`run_real_shadow_eval.py`**。

---

## 一、一键执行步骤（学校 RTX 4090 服务器）

```bash
cd ~/factcheck-slm-lora
git pull origin main
source .venv/bin/activate
nvidia-smi
export CUDA_VISIBLE_DEVICES=1   # 选择剩余显存最充裕的 GPU
export PORT=8015
```

### 1. 用 vLLM 并发 `c=8` 依次评测 3~4 个模型（每个模型约 1~2 分钟）

```bash
mkdir -p shadow_eval/reports

# (1) Qwen2.5-7B-Instruct Base
MODEL_PATH="./models/Qwen2.5-7B-Instruct" SERVED_NAME=qwen25-7b-base PORT=$PORT GPU_MEM_UTIL=0.45 EXTRA_ARGS="--enforce-eager --max-num-seqs 16" bash scripts/05_serve_vllm.sh > outputs/vllm_shadow_base.log 2>&1 &
PID=$!; sleep 35
python shadow_eval/run_real_shadow_eval.py infer \
  --input shadow_eval/real_shadow_eval_400.jsonl \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model qwen25-7b-base \
  --concurrency 8 \
  --output shadow_eval/reports/pred_base7b.json
kill $PID && wait $PID 2>/dev/null || true

# (2) v2.5 7B DoRA+RPO (原生 FP8)
MODEL_PATH="merged_models/qwen25-7b-factcheck-v25-final" SERVED_NAME=factcheck-7b-rpo-fp8 QUANTIZATION=fp8 PORT=$PORT GPU_MEM_UTIL=0.35 EXTRA_ARGS="--enforce-eager --max-num-seqs 16" bash scripts/05_serve_vllm.sh > outputs/vllm_shadow_rpo.log 2>&1 &
PID=$!; sleep 35
python shadow_eval/run_real_shadow_eval.py infer \
  --input shadow_eval/real_shadow_eval_400.jsonl \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model factcheck-7b-rpo-fp8 \
  --concurrency 8 \
  --output shadow_eval/reports/pred_7b_rpo.json
kill $PID && wait $PID 2>/dev/null || true

# (3) （若磁盘上仍有该权重）v2.5 7B SFT-on-Mistakes
# python shadow_eval/run_real_shadow_eval.py infer \
#   --input shadow_eval/real_shadow_eval_400.jsonl \
#   --hf-model merged_models/qwen25-7b-factcheck-v25-stage1 \
#   --adapter-dir outputs/v25-bf16-sft-mistakes-7b/final_adapter \
#   --output shadow_eval/reports/pred_7b_sft_mistakes.json

# (4) Qwen3-14B Zero-Shot (原生 FP8，充当 2 倍参数参照)
MODEL_PATH="./models/Qwen3-14B" SERVED_NAME=qwen3-14b-fp8 QUANTIZATION=fp8 PORT=$PORT GPU_MEM_UTIL=0.45 EXTRA_ARGS="--enforce-eager --max-num-seqs 16" bash scripts/05_serve_vllm.sh > outputs/vllm_shadow_14b.log 2>&1 &
PID=$!; sleep 45
python shadow_eval/run_real_shadow_eval.py infer \
  --input shadow_eval/real_shadow_eval_400.jsonl \
  --base-url "http://127.0.0.1:${PORT}/v1" \
  --model qwen3-14b-fp8 \
  --concurrency 8 \
  --no-think \
  --output shadow_eval/reports/pred_qwen3_14b.json
kill $PID && wait $PID 2>/dev/null || true
```

### 2. 生成汇总对比表与 Top-60 人工快速抽检表，并推回 GitHub

```bash
python shadow_eval/run_real_shadow_eval.py compare \
  --input shadow_eval/real_shadow_eval_400.jsonl \
  --preds \
    "Base-7B:shadow_eval/reports/pred_base7b.json" \
    "7B-DoRA+RPO:shadow_eval/reports/pred_7b_rpo.json" \
    "Qwen3-14B:shadow_eval/reports/pred_qwen3_14b.json" \
  --out-dir shadow_eval/reports \
  --top-review 60

git add shadow_eval/reports/
git commit -m "results(shadow): add 297-sample real multi-channel shadow eval comparison reports"
git push origin main
```

*(若跑了 `pred_7b_sft_mistakes.json`，请一并加进 `--preds` 参数！严禁提交模型权重。)*
