# FactCheck-SLM 小模型两阶段后训练与私有化部署全链路架构复盘

> 本文档系统梳理 `factcheck-slm-lora` 从 **v1 基线 → v2.5 反捷径两阶段后训练 → v3.0 真实多渠道影子验证与原子声明拆分** 的完整工程架构：讲清**数据怎么构建、微调怎么落地、用了哪些核心技术、踩过并解决了哪些真实难点、得到了哪些量化提升**。

---

## 一、全链路系统总架构图

```mermaid
flowchart TD
    subgraph S1["1. 数据工程与防捷径评测体系"]
        D1["14 行业虚构洁净室品牌\n严格按品牌 Group Hold-Out\n(9 Train / 2 Val / 5 Unseen Test)"]
        D2["反捷径反事实构造 (v2.5)\n60 组同声明四类反事实 + E1~E5 槽位乱序\nClaim-Only 3-gram 89.9% -> 28.0%"]
        D3["通用防遗忘混比 (15% General Replay)\n仅混入 Train, 严禁污染 Val/Test"]
        D4["跨集零样本与防遗忘门禁\nFEVER 210 + VitaminC 200\n+ 独立 80 题 (中文30 + GSM8K 50)"]
        D1 --> D2 --> D3
        D2 --> D4
    end

    subgraph S2["2. 两阶段后训练流水线 (RTX 4090 BF16)"]
        T1["Stage-1 SFT 消融\nBF16 LoRA vs DoRA (rsLoRA)\n全量 Attention+MLP + Assistant-Only Loss Mask"]
        T2["真实错例挖掘 (防熵塌缩)\n严禁碰测试品牌 (Anti-Leakage 断言)\nBase-7B 采样 537 训练 + 111 验证\n统一紧凑 JSON 消除空白捷径"]
        T3["Stage-2 偏好对齐消融\nPure Sigmoid DPO (复现似然崩塌)\nvs RPO (sigmoid+sft 锚定修复)\nvs SFT-on-Mistakes (同批错例对照)"]
        T1 --> T2 --> T3
    end

    subgraph S3["3. CPU 安全合并与 vLLM 私有化推理"]
        M1["CPU 零显存全精度合并\nFP16/BF16 safetensors\n(严禁直接合并进 4-bit)"]
        M2["vLLM 私有化部署 (SM89)\n原生 FP8 量化 (-21.5% 显存, 逐字无损)\n+ Automatic Prefix Caching (98.71% 命中)"]
        M3["静态前缀 / 动态尾部 Prompt 布局\nSystem + Truth Base 置顶\n按品牌聚簇并发 (581.55 TPS)"]
        M1 --> M2 --> M3
    end

    subgraph S4["4. 真实线上 GEO 脏数据影子验证 (v3.0)"]
        R1["297 条多渠道真实回答影子对照\n实体消歧过滤 + 原子声明拆分\n(118 父段落 -> 383 原子声明)"]
        R2["混合检索 + bge-reranker-v2-m3\n逐条精排 Top-4 官方证据"]
        R3["7B DoRA+RPO 逐条核验\nFactScore 严重度聚合\nUnverifiable 66.1% -> 44.9%\n硬冲突检出 3x 且稳住低误报"]
        R1 --> R2 --> R3
    end

    S1 --> S2 --> S3 --> S4
```

---

## 二、数据是怎么整理的？（从 v1 到 v2.5 再到 v3.0 真实语料）

### 2.1 输入输出协议设计（为 vLLM Prefix Caching 与代码硬核验而生）
- **静态前缀 + 动态尾部**：把不变的 `SYSTEM_PROMPT` 与品牌官方事实清单 `[E1] ~ [En]` 放在最前面，把每条变化的 `Claim` 放在最后，确保同一品牌批处理时 KV Cache 前缀字节级完全一致（[`src/factcheck_slm/schema.py`](src/factcheck_slm/schema.py)）。
- **严格四分类 + 结构化溯源 JSON**：
  - `Supported`（含等价单位换算，防误报）
  - `Contradicted`（数值冲突、过期证书、虚构型号、属性错配）
  - `Misleading`（口径偷换、以偏概全、隐瞒前置条件）
  - `Unverifiable`（证据未覆盖，严禁脑补或冤枉）
  - 输出强制单行紧凑 JSON：`{"verdict","evidence_id","error_type","rationale"}`，彻底避免下游解析崩溃。

### 2.2 防数据泄漏与防“模板捷径”的 4 层治理
1. **严格按品牌 Group Hold-Out 切分**：绝不按行随机切分！v2.5 共 **14 个虚构跨行业品牌**，9 个品牌进 `train_v25`（828 条 = 720 核验 + 108 通用防遗忘回放），2 个未见品牌进 `val_v25`（160 条），**5 个训练全程完全未见的品牌**进 `test_v25_antishortcut`（240 条），代码级断言零品牌泄漏。
2. **揪出并根治“模板捷径泄漏（Shortcut Leakage）”**（[`src/factcheck_slm/v25_data.py`](src/factcheck_slm/v25_data.py)）：
   - 通过 **Claim-Only 捷径审计**（删掉证据，只看声明用字符 3-gram 找训练集最近邻），发现旧版 v1（`89.92%`）和 v2.0（`96.46%`）仅靠句子模板就能猜中标签，导致 v1-SFT 一上无捷径集暴跌至 `31.69%`。
   - **解法**：v2.5 在 5 个未见品牌上构建 **60 组同声明四类反事实**（38 组声明逐字完全相同，仅改动证据触发四类不同判决）+ 逐条随机打乱 `[E1]~[E5]` 槽位编号，把 3-gram Claim-Only 压到 **`28.03%`**、7B 无证据基线压到 **`21.99%`**（贴近四分类随机 25%）。
3. **15% 通用防遗忘回放（General Replay）+ 独立 80 题门禁**：
   - 仅在训练集混入 108 条通用指令，严禁进入验证/测试集；
   - 评测端单独构建与回放 **0 重叠**的 **80 题通用保留基准**（30 道严格中文格式/代码/拒答题 + 50 道真实 GSM8K 测试题）。
4. **跨语言公开权威基准（零样本迁移验收）**：
   - 引入英文维基公开事实核验集 **FEVER（210 条）** 与反事实对 **VitaminC（200 条）**，训练全程不碰英文数据，用于检验模型学到的是“通用证据核对能力”而非业务过拟合。

---

## 三、微调是怎么做的？（两阶段后训练完整流程）

### Stage-1：监督微调（SFT）—— 4-bit QLoRA 探索 → 全量 BF16 LoRA vs DoRA 消融
- **底座与参数高效结构**：以 `Qwen2.5-7B-Instruct` 为主线（同期对照 `Qwen3-4B` 和 `Qwen3-14B` 零样本）；在 RTX 4090（48GB）上采用 **BF16 LoRA / DoRA + rsLoRA**（`r=16, alpha=32, dropout=0.05`），覆盖全部 7 个 Attention + MLP 投影层（`q/k/v/o/gate/up/down_proj`，可训练参数占 `0.5273%`），同时保留 24GB 单卡适用的 4-bit NF4 QLoRA 配置。
- **Assistant-Only Completion Loss Masking**：将 `system + user` 提示词部分的 `labels` 全部掩码为 `-100`，100% 梯度只回传给助手输出的严格 JSON 判决，避免 LoRA 容量浪费在死记品牌知识文本上（[`scripts/03_train_qlora.py`](scripts/03_train_qlora.py)）。
- **只按验证集选型（严防测试集窥探）**：Stage-1 对比 `7B BF16 LoRA`（`val F1 = 98.75%`）与 `7B BF16 DoRA`（`val F1 = 100.00%`），按验证集选中 DoRA 进入第二阶段。

### Stage-2：真实错例挖掘 → 偏好对齐消融（Pure DPO vs RPO vs SFT-on-Mistakes）
1. **解决 SFT 采样熵塌缩（Entropy Collapse）**：Stage-1 SFT 训 3 轮后，以 `T=1.0` 对训练集采样 7,040 个候选产出 **0 条可用错例**；切换为从 Base-7B 在 Train/Val 品牌采样，挖出 **537 对训练 + 111 对验证（100% 真实模型错题，严禁碰测试品牌）**，并把 `chosen` / `rejected` 统一规范化为紧凑 JSON 消除空白字符捷径（[`scripts/03b_mine_dpo_pairs.py`](scripts/03b_mine_dpo_pairs.py)）。
2. **Reference-Free PEFT DPO / RPO 训练**：在 Stage-1 合并权重上挂载低学习率 LoRA（`lr=1e-5, beta=0.1, 1 epoch`），`ref_model=None` 由 TRL 内部关闭 adapter 计算参考策略 logprobs，节省一半显存（[`scripts/03c_train_dpo.py`](scripts/03c_train_dpo.py)）。
3. **修复纯 Sigmoid DPO 的 `Chosen-Likelihood Displacement` 崩塌**：
   - 纯 Sigmoid DPO 虽然 `rewards/margins = 28.79`、排序准确率 100%，但把正样本对数概率 `logps/chosen` 从 `-0.001` 压崩到 **`-25.08`**，导致输出丢 JSON 引号，严格 JSON 合法率暴跌至 **`28.33%`**；
   - 切换为 **RPO（`loss_type=[sigmoid, sft]`, `loss_weights=[1.0, 1.0]`）** 显式锚定正样本似然，最终 `logps/chosen` 稳在 **`-0.0017`**，JSON 合法率恢复 **`100.00%`**！
4. **同批错例公平对照**：用同一批 537 条错例另训 `7B SFT-on-Mistakes` 与 `7B DoRA+RPO` 做逐 ID 配对回归，并在真实多渠道 297 条数据上验证泛化稳定性。

---

## 四、私有化部署与真实线上影子验证（v3.0）

1. **CPU 零显存全精度合并（[`scripts/04_merge_lora.py`](scripts/04_merge_lora.py)）**：严禁把 LoRA 直接合并进 4-bit 量化权重；统一在 CPU 上以 BF16/FP16 加载基座 + `merge_and_unload()` 导出 `safetensors` 分片（0 MiB GPU 显存占用）。
2. **vLLM 原生 FP8 + Automatic Prefix Caching 私有化上线（[`scripts/05_serve_vllm.sh`](scripts/05_serve_vllm.sh)、[`scripts/06_bench_vllm.py`](scripts/06_bench_vllm.py)）**：同引擎下 BF16 vs 原生 FP8 240 条逐字无损，稳态显存 `-21.5%`，`c=16` 下 APC 命中 `98.71%`，TTFT P95 `-91.1%`，吞吐达 **`581.55 TPS`**。
3. **真实多渠道影子对照 + 原子声明拆分 A/B 消融（[`shadow_eval/reports/shadow_summary.md`](shadow_eval/reports/shadow_summary.md)、[`shadow_eval/reports_atomic_v3/atomic_ablation_summary.md`](shadow_eval/reports_atomic_v3/atomic_ablation_summary.md)）**：
   - 在 297 条真实多渠道回复上，原生 `Base-7B`（64.98%）与 `Qwen3-14B`（66.67%）存在严重告警风暴；`7B-SFT-Mistakes` 退化为过度放行（仅 1/297 `Contradicted`），而 **`7B-DoRA+RPO` 在 100% JSON 合法率与极低误报（7.41%）下精准抓出多项数值/型号真冲突**；
   - 引入 **实体消歧 + 原子声明拆分（118 父段落 → 383 原子声明）+ 逐条精排 Top-4 + FactScore 聚合** 后，`7B-DoRA+RPO` 的 `Unverifiable` 稀释占比从 **`66.10%` 骤降至 `44.92%`（-21.18 pp）**，`Supported` 有效核验翻倍（`22.03% → 44.07%`），硬冲突检出翻 **3 倍（4 → 12）** 且总告警率仍稳在 `11.02%`；同时抽检发现纯正则拆句存在转置表/竞品主语错绑问题，明确了生产端需采用“轻量 LLM 主语感知拆句”的最终架构演进方向。

---

## 五、核心难点 → 采用技术 → 真实量化提升全景表

| 工程/算法难点 | 采用的核心技术 | 真实量化提升（RTX 4090 实测） |
|---|---|---|
| **1. 原生 7B 老好人放行 + 精确编号/口径误导盲区** | Assistant-Only Loss Mask + BF16 DoRA + rsLoRA + RPO 两阶段后训练 | 反捷径 OOD（5 未见品牌, N=240）Macro-F1 **`43.77% → 97.51%` (+53.74 pp)**；误放行 Syc **`6.67% → 0.00%`**；证据编号溯源 **`85.00% → 100.00%`**；碾压 **Qwen3-14B 零样本 (`45.97%`)** |
| **2. 合成数据模板捷径泄漏（评测虚高、真实暴跌）** | Claim-Only 3-gram 审计 + 60 组同声明四类反事实 + `[E1]~[E5]` 槽位乱序 | 3-gram Claim-Only 从 **`89.92%/96.46%` 压至 `28.03%`**（7B 无证据 `21.99%`）；跨语言零样本正向迁移至 **FEVER (`55.72% → 68.34%`, +12.62 pp)** 与 **VitaminC (`58.52% → 67.99%`, +9.47 pp)** |
| **3. SFT 后采样熵塌缩（0 错例）与纯 DPO 格式崩塌** | Base-7B 真实错例挖掘（537 对，零测试泄漏）+ 紧凑 JSON 规范化 + **RPO (`sigmoid+sft`) 似然锚定** | 避免纯 DPO 正样本似然崩塌（`logps/chosen -25.08 → -0.0017`），OOD 严格 JSON 合法率从 **`28.33%` 恢复至 `100.00%`** |
| **4. 领域微调引发灾难性遗忘** | 训练集 15% 通用回放 + 与回放 0 重叠的 80 题独立门禁（中文 30 + GSM8K 50） | 80 题通用保留率不降反升：**`60.00% → 82.50%`**（其中 GSM8K 从 `48% → 78%`） |
| **5. 私有化高并发延迟高、显存贵** | 静态前缀/动态尾部 Prompt 布局 + vLLM APC + Ada SM89 原生 FP8 量化 + CPU 安全合并 | 同引擎 BF16 vs FP8 240 条 **`raw_output` 逐字 0 差异**；稳态显存 **`-21.5%`**；`c=16` 下 APC 命中 **`98.71%`**，TTFT P95 **`1392.71 → 124.46 ms` (-91.1%)**，吞吐 **`220.55 → 581.55 TPS` (2.64×)**，算力仅 **`77.44 GPU·s/千次`**（不到 14B 的一半） |
| **6. 线上真实长段落告警风暴 & `Unverifiable` 稀释** | 297 条真实多渠道影子对照 + 实体消歧 + **原子声明拆分（118 段→383 原子）** + 逐条精排 Top-4 + FactScore 聚合 | 对比原生 7B/14B 的 **65%–86% 告警风暴**，`7B-DoRA+RPO` 精准率远胜 `7B-SFT-Mistakes`；原子拆分使 `Unverifiable` **`66.10% → 44.92%` (-21.18 pp)**、`Supported` 翻倍、硬冲突检出 **3×** 且总告警率稳在 **`11.02%`** |
| **7. 共享 GPU 4-bit 梯度检查点报错 & 显存 OOM** | `use_reentrant=False` + `get_peft_model` 后显式 `enable_input_require_grads()` + 梯度累积稳有效批量 | 彻底解决 `PEFT 0.22 + Transformers 4.57` 报错；支持在 12–24GB 共享卡稳定跑完 7B QLoRA（峰值 `10.66 GiB`）及 48GB 卡跑全量 BF16 LoRA/DoRA/RPO |
