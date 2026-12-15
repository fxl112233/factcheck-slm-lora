# FactCheck-SLM-LoRA (v2.5 Production Post-Training & Private Serving Suite)

> **面向企业品牌事实核验（反“老好人放行偏差”）的小模型两阶段后训练（BF16 LoRA/DoRA + RPO/Mistake-SFT）、反捷径反事实评测、FEVER/VitaminC 跨集零样本迁移与 vLLM 原生 FP8 + Prefix Caching 私有化部署全链路项目**

[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue.svg)]()
[![Post-Training: DoRA + RPO](https://img.shields.io/badge/post--training-DoRA%20%2B%20RPO-8b5cf6.svg)]()
[![vLLM: FP8 + APC](https://img.shields.io/badge/serving-vLLM%20FP8%20%2B%20APC-10b981.svg)]()
[![Tests: 36/36 Passed](https://img.shields.io/badge/tests-36%2F36%20passed-22c55e.svg)]()
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

---

## 1. 核心工程成果速览（RTX 4090 实测）

在 **5 个完全未见品牌的 240 条反捷径反事实测试集**（`test_v25_antishortcut.jsonl`，3-gram Claim-Only 基线压低至 `28.03%`，彻底消除模板捷径）以及 **3 个外部公开基准（FEVER / VitaminC / GSM8K）** 上：

- **7B 小模型全面超越 2 倍参数 14B 零样本基座**：**`7B DoRA+RPO`** 将反捷径 OOD Macro-F1 从 **`43.77%` 提升至 `97.51%`（+53.74 pp）**，高危误放行率（Sycophancy Rate）压至 **`0.00%`**、证据编号溯源 **`100.00%`**，大幅领先 **`Qwen3-14B` 零样本（`45.97%`）**；同批错例训练的 **`7B SFT-on-Mistakes`** 达到 **`98.75%` Macro-F1** 与 `0.00%` 误报率。
- **跨语言/跨领域正向迁移到权威公开集**：在不接触任何英文维基训练数据的前提下，零样本迁移至 **FEVER (`N=210`)** Macro-F1 由 **`55.72% → 68.34%`（+12.62 pp）**、**VitaminC 反事实对 (`N=200`)** 由 **`58.52% → 67.99%`（+9.47 pp）**，均高于 14B 零样本基座。
- **无灾难性遗忘（80 题独立通用门禁反升）**：在与训练集回放零重叠的 **30 道严格中文指令 + 50 道真实 GSM8K 测试题** 上，通过率从 Base `60.00%` 提升至 **`82.50%`**（GSM8K `48% → 78%`）。
- **私有化 vLLM 原生 FP8 + Prefix Caching 极速无损推理**：同引擎对照下 BF16 与原生 FP8 在 240 条 OOD 集上 **`raw_output` 逐字 0 差异**，稳态显存降低 **`21.5%`**；并发 `c=16` 下 APC 前缀命中 **`98.71%`**，TTFT P95 由 **`1392.71 ms` 降至 `124.46 ms`（-91.1%）**，输出吞吐由 `220.55` 跃升至 **`581.55 TPS`（2.64×）**，单千次请求算力仅 **`77.44 GPU·s`**（不到 14B FP8 `148.47 GPU·s` 的一半）。

> 完整实验记录、逐例失效分析与全链路架构复盘见：[`ARCHITECTURE.md`](ARCHITECTURE.md)（全链路架构与难点复盘）、[`reports/V25_GPU_RUN_SUMMARY.md`](reports/V25_GPU_RUN_SUMMARY.md)（v2.5 完整报告）、[`shadow_eval/reports_atomic_v3/atomic_ablation_summary.md`](shadow_eval/reports_atomic_v3/atomic_ablation_summary.md)（v3.0 真实多渠道原子拆分 A/B 报告）、[`reports/v25_ablation_antishortcut.md`](reports/v25_ablation_antishortcut.md)，以及 v1 历史基线 [`reports/GPU_RUN_SUMMARY.md`](reports/GPU_RUN_SUMMARY.md)。

---

## 2. 端到端技术架构（v2.5）

```mermaid
flowchart LR
    AUDIT["1. 反捷径反事实数据引擎\n14 行业虚构品牌严格 Group Hold-Out\n60 组同声明四类反事实 + 证据槽位乱序\nClaim-Only 3-gram 89.9%→28.0%\n+ 15% 通用防遗忘回放"] --> S1["2. Stage-1 SFT 消融\nBF16 LoRA / DoRA / rsLoRA\nAssistant-Only Loss Mask\n跨尺寸对照 4B / 7B / 14B"]
    S1 --> MINE["3. 真实错例挖掘\n严禁碰测试品牌 (Anti-Leakage)\nBase-7B 采样 537 训练 + 111 验证\n统一紧凑 JSON 防格式捷径"]
    MINE --> S2["4. Stage-2 对齐消融\nPure Sigmoid DPO (复现崩塌)\nvs RPO (sigmoid+sft 锚定)\nvs SFT-on-Mistakes (同批错例)"]
    S2 --> EVAL["5. 多维门禁评测\n反捷径 OOD (N=240)\nFEVER (210) + VitaminC (200)\n通用保留 80题 (中文30+GSM8K 50)"]
    S2 --> SERVE["6. CPU 安全合并 & vLLM 私有部署\nBF16 vs 原生 FP8 (SM89)\nAPC 前缀缓存 ON/OFF 2x2\nSSE TTFT / TPOT / TPS 压测"]
```

---

## 3. 真实 GPU 实验发现与全量消融（RTX 4090）

### 3.1 发现 1：模板捷径泄漏审计（Shortcut Leakage Audit）

去掉证据后仅用声明的字符 3-gram 在训练集找最近邻，直接暴露了传统合成评测集的隐蔽漏洞：

| 版本 | 测试集 | 3-gram Claim-Only F1 | 3-gram EvID | 7B Claim-Only F1 | 说明 |
|---|---|---:|---:|---:|---|
| v1 | `data/splits/test.jsonl` (N=108) | 89.92% | 94.44% | — | 模板词泄漏标签；v1-SFT 换到 v2.5 暴跌至 31.69% |
| v2.0 | `data/splits/test_ood_hard.jsonl` (N=72) | 96.46% | 89.39% | — | 困难模板仍存在表面措辞捷径 |
| **v2.5** | **`data/splits/test_v25_antishortcut.jsonl` (N=240)** | **28.03%** | **25.00%** | **21.99%** | 60 组同声明四类反事实 + `[E1]~[E5]` 逐条打乱，接近随机基线 |

### 3.2 12 组模型跨基准全量消融对照

> 评测口径：`OOD` = 5 个未见品牌 240 条反捷径集；`Syc ↓` = 冲突/误导被误判为 `Supported` 比例；`FAR ↓` = 支持/无法核验被误判为 `Contradicted` 比例；`FEVER` (N=210) & `VitaminC` (N=200) 均为零样本迁移；`通用保留` = 30 道中文指令 + 50 道真实 GSM8K。

| 模型 / 阶段 | OOD Macro-F1 | Syc ↓ | FAR ↓ | EvID 溯源 | FEVER F1 | VitaminC F1 | 通用保留 (80题) |
|---|---:|---:|---:|---:|---:|---:|---:|
| `Qwen2.5-7B-Instruct` Base | 43.77% | 6.67% | 7.50% | 85.00% | 55.72% | 58.52% | 60.00% |
| `Qwen2.5-7B` Claim-Only（无证据） | 21.99% | 0.00% | 18.33% | 21.11% | — | — | — |
| `Qwen3-4B` Base | 37.27% | 15.83% | 39.17% | 88.89% | 54.33% | 47.82% | 72.50% |
| `7B v1-SFT`（有捷径旧版） | 31.69% | 28.33% | 3.33% | 80.56% | 51.12% | 48.08% | 77.50% |
| `Qwen3-14B` Zero-Shot (FP8) | 45.97% | 8.33% | 9.17% | 95.00% | 56.86% | 60.64% | 75.00% |
| `Qwen3-4B` BF16 LoRA | 89.72% | 2.50% | 0.00% | 99.44% | 57.00% | 60.12% | 72.50% |
| `7B` BF16 LoRA (rsLoRA) | 97.51% | 0.83% | 0.00% | 99.44% | 60.18% | 56.73% | 80.00% |
| `7B` BF16 DoRA (rsLoRA) | 96.26% | 0.00% | 5.83% | 100.00% | 63.96% | 66.19% | 81.25% |
| `7B` Pure Sigmoid DPO（崩塌对照） | 30.27% | 0.00% | 0.00% | 5.00% | 16.00% | 24.99% | 83.75% |
| **`7B` SFT-on-Mistakes** | **98.75%** | 0.83% | **0.00%** | **100.00%** | 67.36% | 67.69% | 80.00% |
| **`7B` DoRA+RPO (BF16)** | **97.51%** | **0.00%** | 0.83% | **100.00%** | **68.34%** | 67.01% | **82.50%** |
| **`7B` DoRA+RPO (vLLM 原生 FP8)** | **97.51%** | **0.00%** | 0.83% | **100.00%** | 65.54% | **67.99%** | — |

### 3.3 发现 2：纯 Sigmoid DPO 似然崩塌与 RPO 修复（Chosen-Likelihood Displacement）

1. **熵塌缩与真实错例挖掘**：Stage-1 SFT 训 3 轮后，以 `T=1.0` 采样 7,040 个候选产出 `0` 条可用错例；切换为 Base-7B 采样后在 Train/Val 品牌中挖出 **537 训练对 + 111 验证对（100% 真实模型错题，零测试品牌泄漏）**，并统一为紧凑 JSON 消除空白字符捷径。
2. **纯 DPO 格式崩塌**：`7B Pure Sigmoid DPO` 虽然偏好排序准确率达 100%、`rewards/margins = 28.79`，但 `logps/chosen` 从 `-0.001` 暴跌至 **`-25.08`**，输出丢失 JSON 键/值引号，严格 JSON 合法率跌至 **`28.33%`**。
3. **RPO（`loss_type=[sigmoid, sft]`, `loss_weights=[1.0, 1.0]`）锚定修复**：加入 SFT 正样本似然锚定后，最终验证 `logps/chosen` 稳在 **`-0.0017`**，OOD JSON 合法率恢复 **`100.00%`**，并将高危误放行率压到 **`0.00%`**。
4. **RPO vs 错例 SFT 的业务取舍**：同一批 537 条错例上，`SFT-on-Mistakes` OOD F1 更高（`98.75%`）但漏放 1 条数值冲突（`Syc 0.83%`）；`DoRA+RPO` 实现 `0.00%` 误放行与更高 FEVER/通用保留分，残余 6 条错例全部集中在 `competitor_interleaved`（`87.50%`）。

### 3.4 私有化 vLLM 流式 SSE 压测（APC × BF16/FP8 × 14B 成本对照）

合并后的 `7B DoRA+RPO` 在 vLLM 0.17.1 下实测（并发 `c=16`，按品牌聚簇 60 请求流式 SSE；共享 RTX 4090 GPU 1）：

| 部署配置 | 稳态显存 (MiB) | TTFT P50 (ms) | TTFT P95 (ms) | TPOT P50 (ms) | 输出 TPS | RPS | 算力成本 (GPU·s/千次) | APC 命中率 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `7B BF16` + APC **OFF** | 22,198 | 403.37 | 1392.71 | 57.22 | 220.55 | 4.90 | 204.18 | 0.00% |
| `7B BF16` + APC **ON** | 22,198 | 86.44 | 176.20 | 31.26 | 432.94 | 9.61 | 104.02 | **98.71%** |
| **`7B 原生 FP8` + APC ON** | **17,432 (-21.5%)** | **88.40** | **124.46** | **25.25** | **581.55** | **12.91** | **77.44** | **98.71%** |
| `14B 原生 FP8` + APC ON | 22,788 | 122.25 | 219.47 | 41.12 | 335.87 | 6.74 | 148.47 | 98.71% |

- **同引擎无损复核**：同一合并模型在 vLLM 下以 BF16 vs 原生 FP8 推理 `test_v25_antishortcut.jsonl`（240 条），逐条比对 `raw_output` **差异为 0 条**（0.00 pp 损失）。

### 3.5 v3.0 真实多渠道影子验证与原子声明拆分 A/B 消融（`shadow_eval/`）

为验证实验室指标在真实多渠道脏文本（豆包 / 百度 / 千问 / 元宝 / DeepSeek）上的泛化边界，额外构建了 **297 条整段影子对照**（[`shadow_eval/reports/shadow_summary.md`](shadow_eval/reports/shadow_summary.md)）与 **118 条对齐父段 → 383 条原子声明 A/B 消融**（[`shadow_eval/reports_atomic_v3/atomic_ablation_summary.md`](shadow_eval/reports_atomic_v3/atomic_ablation_summary.md)）：

| 模型 | 模式 (`N=118` 同样本父段落) | Supported | Contradicted | Misleading | Unverifiable 占比 ↓ | 综合告警率 (C+M) |
|---|---|---:|---:|---:|---:|---:|
| **`7B-DoRA+RPO`** | Before（整段直出） | 26 (22.03%) | 4 | 10 | 66.10% | 11.86% |
| **`7B-DoRA+RPO`** | **After（原子拆分 + 逐条检索聚合）** | **52 (44.07%)** | **12（3×）** | 1 | **44.92%（-21.18 pp）** | **11.02%（稳住低误报）** |
| `7B-SFT-Mistakes` | Before → After | 56 → 77 | 0 → 4 | 4 → 2 | 49.15% → 29.66% | 3.39% → 5.08% |
| `Base-7B` | Before → After | 9 → 22 | 9 → 29 | 74 → 59 | 19.49% → 6.78% | 70.34% → **74.58%（告警风暴）** |
| `Qwen3-14B` | Before → After | 8 → 12 | 20 → 32 | 59 → 70 | 26.27% → 3.39% | 66.95% → **86.44%（告警风暴）** |

- **核心工程洞察**：真实流量验证了 `7B-DoRA+RPO` 显著优于 `7B-SFT-Mistakes`（后者在 297 条整段上仅报出 1 条 `Contradicted`），并彻底避免了原生 7B/14B 高达 66%–86% 的误报告警风暴；同时引入原子声明拆分后有效核验率翻倍、硬冲突检出翻 3 倍，并定位到线上拆句需由“轻量 LLM 主语感知拆句”替代纯正则硬切以杜绝转置表格主语错绑。

---

## 4. 快速复现指南

### 4.1 离线 CPU 环境与 36 项单测自检
```bash
git clone https://github.com/fxl112233/factcheck-slm-lora.git
cd factcheck-slm-lora
export HF_ENDPOINT=https://hf-mirror.com
bash scripts/00_setup_env.sh
source .venv/bin/activate
pytest -v  # 36/36 passed (零 GPU 依赖，含防泄漏/反捷径/DRY-RUN/SSE 解析全测)
```

### 4.2 v2.5 两阶段后训练与私有化部署命令
```bash
# 1. 重建 v2.5 反捷径切分 + FEVER / VitaminC / GSM8K 外部基准（仓库已内置预生成集）
python scripts/01b_build_v25_and_external.py

# 2. Stage-1 BF16 SFT（可选 LoRA 或 DoRA；24GB 显存可切 configs/v2_qlora_hard.yaml）
python scripts/03_train_qlora.py --config configs/v25_bf16_dora_7b.yaml
python scripts/04_merge_lora.py \
  --base-model Qwen/Qwen2.5-7B-Instruct \
  --adapter-dir outputs/v25-bf16-dora-7b/final_adapter \
  --output-dir merged_models/qwen25-7b-factcheck-v25-stage1

# 3. 仅在 Train/Val 品牌挖掘真实错例并执行 Stage-2 RPO (DPO + SFT Anchor)
python scripts/03c_train_dpo.py --config configs/v25_bf16_dpo_rpo_7b.yaml
python scripts/04_merge_lora.py \
  --base-model merged_models/qwen25-7b-factcheck-v25-stage1 \
  --adapter-dir outputs/v25-bf16-dpo-rpo-7b/final_dpo_adapter \
  --output-dir merged_models/qwen25-7b-factcheck-v25-final

# 4. 启动原生 FP8 + Prefix Caching vLLM 私有化推理服务并运行流式 SSE 压测
MODEL_PATH=merged_models/qwen25-7b-factcheck-v25-final \
SERVED_NAME=factcheck-7b-v25-fp8 \
QUANTIZATION=fp8 PORT=8000 \
bash scripts/05_serve_vllm.sh

python scripts/06_bench_vllm.py \
  --base-url http://127.0.0.1:8000/v1 \
  --model factcheck-7b-v25-fp8 \
  --output reports/v25_vllm_fp8_apc_on.json
```

---

## 5. 目录结构

```text
factcheck-slm-lora/
├── configs/
│   ├── v25_bf16_lora_7b.yaml         # Stage-1 7B BF16 LoRA+rsLoRA 配置
│   ├── v25_bf16_dora_7b.yaml         # Stage-1 7B BF16 DoRA+rsLoRA 配置
│   ├── v25_bf16_dpo_7b.yaml          # Stage-2 Pure Sigmoid DPO 对照配置
│   ├── v25_bf16_dpo_rpo_7b.yaml      # Stage-2 RPO (sigmoid+sft 锚定) 生产配置
│   ├── v25_bf16_sft_mistakes_7b.yaml # Stage-2 同批错例 SFT 对照配置
│   ├── v25_bf16_lora_qwen3_4b.yaml   # Qwen3-4B 跨尺寸对照配置
│   └── qwen25_7b_{qlora_24g,v100_32g,lora_a100}.yaml  # v1/多卡型适配配置
├── data/splits/                      # v2.5 反捷径切分 + DPO 错例对 + FEVER/VitaminC/GSM8K 外部集
├── reports/
│   ├── V25_GPU_RUN_SUMMARY.md        # v2.5 完整实验报告（含逐例失效分析与 SSE 压测）
│   ├── v25_ablation_{antishortcut,fever,vitaminc}.md  # 12 模型跨基准消融表
│   └── GPU_RUN_SUMMARY.md            # v1 历史基线报告
├── src/factcheck_slm/
│   ├── schema.py                     # APC 友好 Prompt 模板 + 严格四分类 Pydantic 校验
│   ├── v25_data.py                   # 反捷径反事实数据引擎 + 3-gram 捷径审计 + 槽位乱序
│   ├── hard_data.py                  # 14 行业虚构品牌 + 5 类生产困难样本生成器
│   ├── chat.py                       # 跨模型家族 (Qwen2.5 / Qwen3) Chat 模板适配
│   └── metrics.py                    # Macro-F1 / Sycophancy / FAR / 分场景消融指标引擎
├── scripts/
│   ├── 01b_build_v25_and_external.py # 构建 v2.5 反捷径集与 FEVER/VitaminC/GSM8K 基准
│   ├── 02_eval_benchmark.py          # vLLM HTTP / 本地 HF / Claim-Only / Mock 评测器
│   ├── 02b_eval_general_retention.py # 80 题独立防遗忘门禁（严格中文 30 + GSM8K 50）
│   ├── 03_train_qlora.py             # BF16/4-bit LoRA/DoRA/rsLoRA/NEFTune 训练器
│   ├── 03b_mine_dpo_pairs.py         # 严格防泄漏错例挖掘器（含紧凑 JSON 规范化）
│   ├── 03c_train_dpo.py              # Reference-Free PEFT DPO / RPO (sigmoid+sft) 训练器
│   ├── 04_merge_lora.py              # CPU 零显存安全合并 LoRA 至 BF16/FP16 safetensors
│   ├── 04b_quantize_awq.py           # 离线 4-bit AWQ 校准脚本（附 SM89 原生 FP8 指南）
│   ├── 05_serve_vllm.sh              # vLLM + APC + 原生 FP8 私有化推理启动脚本
│   ├── 06_bench_vllm.py              # SSE 流式 TTFT / TPOT / TPS / APC 并发压测
│   └── 07_compare_reports.py         # 2 阶段与 N 阶段跨基准消融报表生成器
├── ARCHITECTURE.md                   # v1 -> v2.5 -> v3.0 全链路架构与技术难点深度复盘
├── shadow_eval/                      # v3.0 297 条真实多渠道影子验证 + 383 条原子声明 A/B 消融报告
├── tests/                            # 36 项离线 CPU 自动化测试（36/36 passed）
```
