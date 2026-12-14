# FactCheck-SLM-LoRA

> **面向企业品牌事实核验（反“老好人放行偏差”）的小模型 QLoRA/LoRA 微调、独立 Hold-Out 评测与 vLLM 私有化部署全链路实战项目**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)]()
[![PEFT QLoRA](https://img.shields.io/badge/fine--tuning-PEFT%20QLoRA-8b5cf6.svg)]()
[![vLLM Serving](https://img.shields.io/badge/serving-vLLM%20APC-10b981.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 1. 为什么做这个项目？（真实工程痛点）

在企业级 GEO 品牌事实准确度检测与合规审计场景中，直接使用开源 7B 小模型（如 `Qwen2.5-7B-Instruct`）担任事实裁判存在 3 个典型工程痛点：
1. **严重“老好人放行偏差（Sycophancy Bias）”**：面对公网大模型“语气正面但数值夸大”或“口径偷换（如把 100+ 直连 + 500+ 合作偷换成 500+ 直连）”的声明，7B 基座模型倾向判 `Supported` 放行，高危冲突召回率极低。
2. **精确编号与过期证书盲区**：难以区分同前缀的新旧证书编号（如有效 `ISO-27001-NC-2026` vs 已废止 `ISO-27001-NC-2023`）或编造的虚构 SKU。
3. **云端大模型成本与数据隐私受限**：每天数万份监测文档全量调用云端强模型成本高，且高合规政企客户要求知识库与核验推理**私有化部署在本地单卡 GPU** 上。

本仓库提供从 **防泄漏数据构造/蒸馏 → QLoRA/LoRA 微调（Assistant-Only Loss Masking）→ Base vs SFT 独立未见品牌对比评测 → LoRA 合并与 vLLM Automatic Prefix Caching 私有化部署压测** 的完整闭环代码，可在高校/实验室单张 GPU（**RTX 3090/4090 24GB、V100 32GB、A100/A800 40GB/80GB**）一键复现。

---

## 2. 端到端技术路线

```mermaid
flowchart LR
    DATA["1. 防泄漏数据流水线\n10 虚构行业品牌\n严格按品牌 Group Hold-Out\n(6 Train / 1 Val / 3 Unseen Test)\n+ 去重 + 15% 通用防遗忘混比"] --> BASE["2. 基座评测\nBase Qwen2.5-7B\n记录 Sycophancy / F1 基线"]
    DATA --> TRAIN["3. QLoRA / LoRA 微调\nAll Attention+MLP 投影层\nAssistant-Only Loss Mask\n自动识别 BF16/FP16"]
    TRAIN --> MERGE["4. CPU 安全合并 LoRA\nFP16/BF16 safetensors\n(严禁直接合并进 4-bit)"]
    MERGE --> VLLM["5. vLLM 私有化部署\n--enable-prefix-caching\nDocker Compose / OpenAI API"]
    VLLM --> SFT["6. SFT 同口径评测 & 压测\nBase vs SFT 对比报表\nCold vs Warm APC 吞吐压测"]
```

---

## 3. 核心工程设计亮点

- **零数据泄漏评测集（Strict Brand-Group Hold-Out）**：`test.jsonl` 全部由训练阶段**从未见过**的 3 个全新行业品牌构成，验证模型真正学到了“严格比对事实基准与口径差异”的能力，而非背诵训练集参数。
- **反遗忘通用指令混比（General Replay 15%）**：仅向 `train.jsonl` 混入约 15% 通用 JSON 抽取与代码/日志分类指令，避免微调后通用格式遵循能力退化。
- **Assistant-Only Completion Loss Masking**：将 `system + user` 提示词部分的 `labels` 全部掩码为 `-100`，仅对助手输出的严格 JSON 判决计算交叉熵损失，大幅提升小样本 LoRA 收敛效率。
- **多卡型自适应配置（3 套现成 YAML）**：
  - `configs/qwen25_7b_qlora_24g.yaml`：单卡 24GB（RTX 3090 / 4090 / L4）4-bit NF4 QLoRA
  - `configs/qwen25_7b_v100_32g.yaml`：单卡 32GB V100（Volta 架构不支持原生 bf16 → 严格 `fp16`）
  - `configs/qwen25_7b_lora_a100.yaml`：单卡 A100 / A800 / H800（全量 BF16 LoRA `r=32`）
- **KV Prefix Caching 友好 Prompt 布局 + vLLM APC**：将不变的 `SYSTEM_PROMPT + 官方 Truth Base` 放在最前方、动态 `Claim` 放在末尾，按品牌聚簇批处理，在私有化 vLLM（`--enable-prefix-caching`）上直接吃满前缀缓存加速。

---

## 4. 真实 GPU 实测结果（RTX 4090 · 3 个完全未见品牌 N=108）

> 完整实测记录、逐例对比与排障日志详见 [`reports/GPU_RUN_SUMMARY.md`](reports/GPU_RUN_SUMMARY.md)、[`reports/comparison.md`](reports/comparison.md)、[`reports/training_metrics.jsonl`](reports/training_metrics.jsonl) 与 [`reports/vllm_bench.json`](reports/vllm_bench.json)。

### 4.1 Base vs QLoRA SFT 未见品牌评测对照（`test.jsonl`, N=108）

测试集由训练与验证阶段**完全未见过**的 3 个全新品牌（`aurora_lake`、`axis_forge`、`dew_craft`，各 36 条）组成，零数据泄漏：

| 评测指标 | Base (`Qwen2.5-7B-Instruct`) | QLoRA SFT (`factcheck-7b-sft`) | 变化 (Delta) |
|---|---:|---:|---:|
| **JSON 严格合法率 (%)** | 100.00% | **100.00%** | 0.00 pp |
| **4 分类总体准确率 (%)** | 83.33% | **98.15%** | **+14.82 pp** |
| **Macro-F1 (%)** | 82.67% | **98.29%** | **+15.62 pp** |
| **高危冲突召回率 `Contradicted Recall` (%)** | 83.33% | **94.44%** | **+11.11 pp** |
| **口径误导召回率 `Misleading Recall` (%)** | 54.17% | **100.00%** | **+45.83 pp** |
| **综合幻觉检出率 (`Contradicted+Misleading`)** | 91.67% | **100.00%** | **+8.33 pp** |
| **精确编号/虚构型号陷阱准确率 (%)** | 66.67% | **100.00%** | **+33.33 pp** |
| **证据编号溯源准确率 (%)** | 71.11% | **91.11%** | **+20.00 pp** |
| **误报率 `False Alarm Rate` (↓)** | 0.00% | **0.00%** | 0.00 pp |

**核心提升洞察**：
- 原生 7B 在严格提示词下虽未把冲突直接标成 `Supported`，但会把 **5/6 的虚构型号“软放行”为 `Unverifiable`**，且大量混淆 `Misleading`（口径偷换/过度泛化）与 `Contradicted`（`Misleading Recall` 仅 54.17%）；
- 经 4-bit NF4 QLoRA（`r=16, alpha=32`，全量 Attention + MLP，可训练参数 `0.5273%`，Assistant-Only Loss Mask，有效批量 `1×16=16`，3 epochs / 48 steps，耗时 `16.01 min`，峰值显存 `10.66 GiB`）微调后，`train_loss` 从 `1.3507` 降至 `0.0495`，未见品牌验证集 `eval_loss` 从 `0.2528 (step 20)` 降至 **`0.1104 (step 40)`**，未见品牌测试集 Macro-F1 跃升至 **`98.29%`**、虚构型号与过期证书陷阱达 **`100.00%`**。

### 4.2 vLLM 私有化部署与 Automatic Prefix Caching 压测

将 LoRA 在 CPU 上安全合并至 BF16 `safetensors`（~15GB，零占 GPU 显存），通过 `vLLM 0.17.1` 开启 `--enable-prefix-caching --enable-prompt-tokens-details` 私有化部署（单卡显存占用 `15.0 GiB`，34s 启动就绪）：

| 压测阶段 | 请求数 | 并发 | 墙钟耗时 (s) | RPS | 输出 TPS | P50 / P95 (ms) | APC 前缀缓存命中率 |
|---|---:|---:|---:|---:|---:|---:|---:|
| `cold_warmup` | 1 | 1 | 2.60 | 0.39 | 17.72 | 2572.93 / 2572.93 | 0.00% |
| `warm_clustered` | 32 | 4 | 24.06 | **1.33** | **69.49** | 2809.31 / 4031.07 | **92.64%** |

---

## 4.3 v2.0 生产级后训练与私有化推理架构升级（Ready for GPU Ablation）

在 v1 基线之上，仓库已升级为 **v2.0 生产级两阶段后训练与量化部署流水线**（详见执行手册 [`AGENT_RUNBOOK_V2.md`](AGENT_RUNBOOK_V2.md)）：
1. **生产真实脏数据与 OOD 压力集 (`src/factcheck_slm/hard_data.py`)**：扩充至 **14 个无泄漏行业品牌**（9 Train / 2 Val / 3 Unseen Test，`train_v2.jsonl` 611 条 + `val_v2.jsonl` 118 条 + `test_ood_hard.jsonl` 72 条），覆盖 5 类线上高难陷阱：竞品交叉长段落 (`competitor_interleaved`)、Markdown 对比表格单格篡改 (`markdown_table`)、等价单位换算硬正例 (`unit_equivalence`，严防误报)、三真一假复合长句 (`compound_multi_claim`)、对抗改写 (`adversarial_paraphrase`)。
2. **Stage-1 SFT 进阶消融（QLoRA + rsLoRA + NEFTune vs DoRA）**：`scripts/03_train_qlora.py` 原生支持 `use_rslora`、`use_dora` 与 `neftune_noise_alpha`，配备 OOM 安全的 `configs/v2_qlora_hard.yaml` 与 `configs/v2_dora_hard.yaml`。
3. **Stage-2 在线错题挖掘 → DPO 偏好对齐 (`scripts/03b_mine_dpo_pairs.py`, `scripts/03c_train_dpo.py`)**：严格限定仅从 Train/Val 品牌挖掘真实 on-policy 错题与边界对比对（`dpo_train.jsonl` 310 对 / `dpo_val.jsonl` 69 对，零测试品牌泄漏断言），通过 `trl.DPOTrainer`（Reference-Free PEFT DPO）精雕 `fake_sku`、`Misleading` 与 `unit_equivalence` 决策边界。
4. **灾难性遗忘量化门禁 (`scripts/02b_eval_general_retention.py`)**：30 条与训练集 `general_replay` 零重叠的独立通用评测（算术换算、严格 JSON 抽取、代码/SQL、格式遵循、拒答），对比 Base vs SFT+DPO 通用能力保留率。
5. **私有化部署量化对比 (`scripts/05_serve_vllm.sh`, `scripts/04b_quantize_awq.py`)**：支持 RTX 4090 (Ada SM89) 零校准原生 `QUANTIZATION=fp8` 在线推理与离线 4-bit AWQ 校准，配合 `scripts/07_compare_reports.py --reports` 输出多阶段消融与分场景困难样本拆解表。

*(注：以上测试运行在共享 RTX 4090 GPU 上，与后台任务并行；`warm_clustered` 按品牌聚簇连续请求，实测前缀缓存命中率达 92.64%。)*

---

## 5. 学校 GPU 服务器 7 步手把手复现指南

> 推荐配置：任意 Linux GPU 服务器（单卡显存 ≥ 24GB，磁盘剩余空间 ≥ 40GB，Python ≥ 3.10）。国内高校服务器默认启用 `HF_ENDPOINT=https://hf-mirror.com` 镜像加速，无需科学上网即可高速下载 Qwen 权重。

### Step 0：拉取仓库 & 一键装环境
```bash
git clone https://github.com/fxl112233/factcheck-slm-lora.git
cd factcheck-slm-lora

# 一键建 venv、装 PyTorch/PEFT/TRL/vLLM 并跑离线 CPU 自检单测
export HF_ENDPOINT=https://hf-mirror.com
bash scripts/00_setup_env.sh
source .venv/bin/activate
```
*(若学校服务器下载 HuggingFace 镜像较慢，也可改用 ModelScope：`pip install modelscope && modelscope download --model Qwen/Qwen2.5-7B-Instruct --local_dir ./models/Qwen2.5-7B-Instruct`，随后在训练/评测命令里加 `--model-override ./models/Qwen2.5-7B-Instruct` 即可！)*

### Step 1：生成（或用 Teacher 模型扩增）防泄漏数据集
仓库已自带开箱即用的 `data/splits/{train,val,test}.jsonl` 基线数据集；如果你想用 DeepSeek / Qwen-Max / 硅基流动等 Teacher API 把训练集扩充到 1,000+ 条更丰富的真实口语变体，执行：
```bash
# 可选：离线重建基线集（零 API 成本）
python scripts/01_generate_dataset.py --out-dir data/splits

# 进阶推荐：用 Teacher API 扩增训练集（仅扩增 train.jsonl，不动测试集！）
python scripts/01_generate_dataset.py --out-dir data/splits \
  --teacher-base-url https://api.deepseek.com/v1 \
  --teacher-api-key "$DEEPSEEK_API_KEY" \
  --teacher-model deepseek-chat \
  --paraphrase-multiplier 3
```

### Step 2：跑微调前 Base 模型评测（拿到真实“微调前”基线数字！）
```bash
python scripts/02_eval_benchmark.py \
  --hf-model Qwen/Qwen2.5-7B-Instruct \
  --split data/splits/test.jsonl \
  --output reports/base_eval.json
```

### Step 3：启动 QLoRA / LoRA 微调（按服务器显卡选对应 YAML）
```bash
# 24GB 显卡 (3090 / 4090)：约 10–18 分钟
python scripts/03_train_qlora.py --config configs/qwen25_7b_qlora_24g.yaml

# 32GB V100 显卡：
# python scripts/03_train_qlora.py --config configs/qwen25_7b_v100_32g.yaml

# 40GB / 80GB A100 / A800 显卡：约 5–8 分钟
# python scripts/03_train_qlora.py --config configs/qwen25_7b_lora_a100.yaml
```
训练过程自动保存：
- 最佳验证 Loss 对应的 LoRA 权重：`outputs/.../final_adapter/`
- 逐步训练遥测日志（`loss` / `eval_loss` / `grad_norm` / `lr`）：`outputs/.../training_metrics.jsonl`

### Step 4：将 LoRA 权重安全合并进 FP16/BF16 基座
```bash
python scripts/04_merge_lora.py \
  --base-model Qwen/Qwen2.5-7B-Instruct \
  --adapter-dir outputs/qwen25-7b-factcheck-qlora-24g/final_adapter \
  --output-dir merged_models/qwen25-7b-factcheck-sft
```

### Step 5：用 vLLM 启动私有化 OpenAI 兼容推理服务（开启 Prefix Caching）
```bash
# 方式 A：直接本机启动（新开一个 tmux/screen 窗口）
MODEL_PATH=merged_models/qwen25-7b-factcheck-sft \
SERVED_NAME=factcheck-7b-sft \
PORT=8000 \
bash scripts/05_serve_vllm.sh

# 方式 B：Docker Compose 容器化私有部署
# docker compose -f docker-compose.vllm.yml up -d
```

### Step 6：对私有化部署的 SFT 模型跑同口径评测 + vLLM APC 吞吐压测
```bash
# 6A. 同口径测试集评测
python scripts/02_eval_benchmark.py \
  --base-url http://127.0.0.1:8000/v1 \
  --model factcheck-7b-sft \
  --split data/splits/test.jsonl \
  --output reports/sft_eval.json

# 6B. 冷启动 vs 按品牌聚簇 Prefix Caching 吞吐与延迟压测
python scripts/06_bench_vllm.py \
  --base-url http://127.0.0.1:8000/v1 \
  --model factcheck-7b-sft \
  --concurrency 4 \
  --num-requests 32 \
  --output reports/vllm_bench.json
```

### Step 7：生成 Base vs SFT 对比报表（直接拿到真实战绩填简历！）
```bash
python scripts/07_compare_reports.py \
  --base reports/base_eval.json \
  --sft reports/sft_eval.json \
  --out reports/comparison.md
```

---

## 6. 目录结构

```text
factcheck-slm-lora/
├── configs/
│   ├── qwen25_7b_qlora_24g.yaml      # 24GB 3090/4090 NF4 QLoRA 配置
│   ├── qwen25_7b_v100_32g.yaml       # 32GB V100 FP16 LoRA 配置
│   └── qwen25_7b_lora_a100.yaml      # 40/80GB A100/A800 BF16 LoRA 配置
├── data/splits/                      # 预生成脱敏防泄漏切分集（train / val / test + manifest）
├── src/factcheck_slm/
│   ├── schema.py                     # APC 友好 Prompt 模板 + 严格四分类 Pydantic 校验
│   ├── data_pipeline.py              # 10 行业虚构品牌语料 + 去重 + Group Split + 15% 防遗忘混比
│   └── metrics.py                    # Macro-F1 / Sycophancy Rate / False Alarm / Exact-ID 指标引擎
├── scripts/
│   ├── 00_setup_env.sh               # Linux GPU 服务器一键装环境（内置 hf-mirror）
│   ├── 01_generate_dataset.py        # 离线构建 + Teacher API 蒸馏扩增
│   ├── 02_eval_benchmark.py          # vLLM HTTP / 本地 HF / Mock 三模式评测器
│   ├── 03_train_qlora.py             # Assistant-Only Loss Mask QLoRA/LoRA 训练器
│   ├── 04_merge_lora.py              # CPU 零显存溢出合并 LoRA 到 safetensors
│   ├── 05_serve_vllm.sh              # vLLM + Automatic Prefix Caching 私有化启动脚本
│   ├── 06_bench_vllm.py              # Cold vs Warm APC 并发吞吐与 P95 延迟压测
│   └── 07_compare_reports.py         # Base vs SFT Markdown 对比报表生成器
├── docker-compose.vllm.yml           # Docker GPU 一键私有化部署编排
└── tests/                            # CPU 离线全套单元测试（无需 GPU 即可秒跑）
```
