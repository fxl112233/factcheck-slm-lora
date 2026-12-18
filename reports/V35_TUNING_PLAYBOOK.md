# 大模型后训练（SFT / DoRA / DPO / RPO / GRPO）与 vLLM 推理部署实战调参手册

> 本文档整理自 `factcheck-slm-lora` 项目从 **v1.0 → v2.5 → v3.0 → v3.5** 全流程在双卡 RTX 4090（48 GB）上的**真实炼丹日志、踩坑现场、遥测诊断与调参前后定量对照**。所有结论均对应仓库内可复现的真实指标文件，无理论空谈。

---

## 一、数据与防作弊审计（调参之前先排“假高分”）

### 经验 1：动手训练前必须跑 Claim-Only / N-gram 捷径审计
- **踩坑现场**：v1（`test.jsonl`）和 v2.0（`test_ood_hard.jsonl`）在完全遮蔽证据、仅靠字符 3-gram Jaccard 最近邻检索时就能拿到 **89.92% / 96.46% Macro-F1**，说明模型根本没学“证据核验”，只是在背“声明句式模板”。结果 v1-SFT 在旧集拿 98.29%，换到真实反捷径集直接掉到 **31.69%**，FEVER 甚至比 Base 还差（`55.72% → 51.12%`）。
- **调参/工程解法**：构造**分组反事实数据（同一句声明配 4 套不同官方真值库对应 4 类判决 + 随机打乱 `[E1]~[E5]` 槽位）**，把 3-gram 基线压到 **28.03%**、7B Claim-Only 压到 **21.99%**（接近 4 分类随机猜测 25%）。
- **通用准则**：任何判别/核验/RAG 任务，在调第一个 learning rate 之前，先跑一遍**无上下文基线（Context-Blind Baseline）**；若无上下文分数 > 随机基线 +15 pp，先修数据，不要浪费卡时调模型。

---

## 二、SFT / PEFT 调参（QLoRA / BF16 LoRA / rsLoRA / DoRA）

### 经验 2：显存够时直接上 BF16 LoRA + rsLoRA，跨领域泛化优先 DoRA
- **实测对照**（同一批 828 条数据、完全相同超参，仅切 `use_dora`）：
  - `7B BF16 LoRA (rsLoRA)`：`val_v25 = 98.75%`、FEVER `60.18%`、VitaminC `56.73%`（峰值 18.7 GB，耗时 1,768s）；
  - `7B BF16 DoRA (rsLoRA)`：`val_v25 = 100.00%`、**FEVER `63.96%`（+3.78 pp）**、**VitaminC `66.19%`（+9.46 pp）**（峰值 19.3 GB，耗时 6,399s，约 3.6× 慢）。
- **调参准则**：
  - 目标模块一定全覆盖 Attention + MLP 共 7 层（`q/k/v/o/gate/up/down_proj`），`r=16, alpha=32` 配合 `use_rslora=true` 最稳；
  - 始终开启 `assistant_only_loss=true`，防止把容量浪费在拟合几百字的 System Prompt 和真值库上；
  - 训练时间宽裕且看重跨领域泛化时选 **DoRA**；做快速迭代/多轮实验时选 **LoRA + rsLoRA**。

### 经验 3：通用回放（General Replay）不是锦上添花，而是保命项
- **实测对照**：
  - `v2.5 DoRA+RPO` / `v3.5 Cold-Start SFT` 在训练集中混入 **13%（108/828）通用指令与数学回放**，80 题通用保留（中文 30 + GSM8K 50）不降反升（`60.0% → 76.25% / 82.5%`），中文 `json_extraction` 保持 **6/6 = 100%**；
  - `v3.5 Run 1 / Run 2`（纯 R1-Zero RLVR，未混入无 `<think>` 的通用回放）虽然其余 4 类中文题 24/24 全对，但在 **6 道通用 JSON 抽取题上全部强行输出 `<think>` 导致 `0/6 = 0.0%`**。
- **调参准则**：只要任务带特定格式标签（`<think>` / 严格 JSON），无论是 SFT 还是 RLVR，都必须混入 **10%~15% 的无该格式通用回放样本**，否则极易触发“格式过泛化（Format Over-Triggering）”。

### 经验 4：别把供二阶段 RL 用的 SFT 训太久（谨防熵塌缩！）
- **踩坑现场**：v2.5 的 3-epoch DoRA 在 `val_v25` 拿到 100% 后，我们用 `T=1.0` 对训练集做 7,040 次策略采样，**可用错例数为 0**——策略已完全确定性坍缩，根本无法做 on-policy 错例挖掘或在线 RL；
- **对比验证**：v3.5 将冷启动严格限制在 **1 epoch（52 步，`lr=1.0e-4`）**，`val_v25 = 88.14%`（故意不训满），虽然模板段 token 熵已降至 `0.003~0.008`，但在困难决策分叉点仍保留了 `reward_std = 0.90~1.12`，使二阶段 Dr.GRPO 成功把 OOD 从 **`79.75%` 一举推高到 `91.63%`（+11.88 pp）**。
- **调参准则**：**SFT-for-Delivery（直接交付）训 2~3 epoch；SFT-for-RL（冷启动）只训 0.5~1 epoch**，验收标准不是 `eval_loss` 越低越好，而是 `T=1.0` 采样下 `reward_std > 0.3` 且 `frac_reward_zero_std < 0.5`。

---

## 三、离线偏好对齐调参（DPO → RPO vs SFT-on-Mistakes）

### 经验 5：DPO 绝对不能只看 `rewards/accuracies`，必须盯死 `logps/chosen`！
- **踩坑现场（经典 Chosen-Likelihood Displacement）**：
  - `v25-bf16-dpo-7b`（纯 Sigmoid DPO，`beta=0.1, lr=2e-5, 2 epochs`）训练日志里 `rewards/accuracies = 100%`、`rewards/margins = 28.79`，表面看“训得极其完美”；
  - 实际一测 OOD，**JSON 合法率暴跌至 28.33%**（输出 `{"verdict":Contradicted,...}` 漏掉双引号）。
  - 回查遥测一针见血：**`logps/chosen` 从第 5 步的 `-0.0011` 崩塌到验证集的 `-25.08`**！模型靠“同时拉低正负样本似然，但把负样本拉得更低”来刷高 margin，把正常语法 token 的概率一并打穿了。
- **调参解法（RPO = DPO + SFT Anchor）**：
  - 在 `TRL DPOConfig` 中切为 **`loss_type: [sigmoid, sft], loss_weights: [1.0, 1.0]`**，同时将学习率减半（`2e-5 → 1e-5`）、轮数减为 `1 epoch`；
  - 结果：`logps/chosen` 稳回 **`-0.0017`**，JSON 合法率 **100.00%**，OOD Macro-F1 **97.51%**、Sycophancy **0.00%**、FEVER **68.34%**。
- **同数据对照**：用完全相同的 537 条错例只做正例 `SFT-on-Mistakes`，OOD F1 更高（`98.75%`）但漏放 1 条数值冲突（`Sycophancy = 0.83%`）；**业务追求零误放行底线时选 RPO，追求极简总分时选 SFT-on-Mistakes**。
- **反捷径细节**：构造 DPO 偏好对时，必须把 `chosen` 与 `rejected` 统一序列化为相同缩进/空格的紧凑 JSON，否则 DPO 10 步就能靠“有无空格”把 margin 刷爆。

---

## 四、在线 RLVR 调参（GRPO / Dr.GRPO / DAPO Clip-Higher）

### 经验 6：奖励设计要“连续多维 + 正确性门控 + 非对称风险权重”
- **为什么要拆 5 维而不是 0/1 二值奖励**：二值奖励极易导致同一 prompt 的 8 条 rollout 全 0 或全 1（`frac_reward_zero_std → 1.0`），浪费算力；我们将奖励拆为 `format (+0.5) + verdict_risk (+1.0/-1.0/-0.4) + evidence (+0.4) + gated_error_type (+0.25) + gated_concise_think (+0.15)`，Run 1 第 1 步起 `reward_std` 即达 **`0.97~1.19`**。
- **防 Reward Hacking 的两个门控**：
  1. `error_type` 必须以 `pred_verdict == gold_verdict` 为门控，否则模型会在不确定时瞎填 `none` 蹭分；
  2. `concise_think` 必须以答对为门控，否则模型会输出 30 字的短错答案骗长度奖励（实测加了门控后，4 轮实验输出长度稳定在 **`111~133 tokens`**，零长度爆炸）。
- **非对称风险权重的真实威力与副作用**：把 Sycophancy 设 `-1.0`、FAR 设 `-0.4` 后，Run 2/Run 3 在多个困难类实现 **`0.0% Sycophancy`**；但副作用是在模型本身不自信的 `unit_equivalence` 上倾向宁杀错不放过（Run 3 `unit FAR = 37.5%`）。业务上线前可根据误放行与误报的成本比直接调这两个权重系数。

### 经验 7：用 `Dr.GRPO + scale_rewards=none + DAPO Clip-Higher` 治标准 GRPO 两大顽疾
- **问题 1（标准 GRPO 梯度尖峰）**：Run 1 使用 `loss_type=grpo, scale_rewards=group`，当组内 8 条样本奖励接近时，除以极小的 `group_std` 放大梯度，导致 Step 1 / Step 6 出现 **`grad_norm = 8.138 / 7.573`** 与 `kl = 0.249` 尖峰。
- **问题 2（`num_iterations=1` 时 Clip-Higher 形同虚设）**：Run 1 设 `num_iterations=1`，每批 rollout 只做 1 次梯度更新，$\pi_\theta / \pi_{\text{old}} \equiv 1$，`clip_ratio/high_mean` 全程 **`0.0000`**。
- **Run 2 联合调参处方**：
  - 切 `loss_type: dr_grpo, scale_rewards: none`（消除小方差除法爆炸与长度偏置）→ **`max_grad_norm` 从 `8.138` 骤降至 `0.606`**；
  - 注意：`scale_rewards=none` 后未归一化优势幅值变小，**学习率应相应上调 ~1.5×（`1.5e-5 → 2.0e-5`）**；
  - 设 `num_iterations: 2` + `epsilon: 0.2, epsilon_high: 0.28` + `mask_truncated_completions: true` → 真正激活 DAPO 上界裁剪（`clip_high = 0.0015~0.0081`），训练耗时反而缩短 **21.5%**，OOD `Contradicted Recall` 暴涨 **`+15.0 pp`**、`FAR` 清零至 **`0.00%`**、`EvID` 涨 **`+9.44 pp`**。

### 经验 8：识别并缓解 R1-Zero 的“零先验探索饥饿（Exploration Starvation）”
- **诊断信号**：Run 1 第 100 步 `Supported F1 = 89.7%`、`Contradicted F1 = 82.9%`，但 `Unverifiable` 召回仅 `17.5%`。抽检 `<think>` 发现模型其实想对了（*“线上客户未提及”*），但受 Base-7B `P(Unverifiable)≈0%` 先验拖累，8 条 rollout 全判 `Misleading` 导致 `reward_std=0` 无梯度，同时 `beta=0.04` 不断把策略往 Base 拉回。
- **Run 2 调参缓解**：提高采样温度 `temperature: 0.9 → 1.15`、放宽 KL `beta: 0.04 → 0.01`，将均 `entropy` 从 `0.367` 推至 `0.574`，`zero_std` 从 `0.283` 降至 `0.211`，`val_v25 Unverifiable F1` 从 `48.28%` 升至 **`56.14%`**。
- **架构选择结论**：**如果某类输出在 Base 模型里先验接近 0（如专有业务口径边界），纯 R1-Zero 很难仅靠随机探索刷到 95%+，必须用轻冷启动补齐先验支持（Run 3 `Unverifiable F1` 直接达 `95.0%`）；而纯 R1-Zero 的真正强项在于零模板偏置的跨领域/跨语言迁移（FEVER `65.6%`、VitaminC `63.6%`）**。

### 经验 9：CoT 冷启动模板的“两大致命坑”（Run 3 → Run 4 亲踩实证）
1. **坑一：先定论、后算账（Premature Conclusion Commitment）**
   - Run 3 冷启动写成 `3. 核对数值与单位后发现冲突：5分钟折合300秒...`，模型还没算换算就先在 `3.` 押注“发现冲突”，导致生成自相矛盾的 `5分钟折合300秒，与300秒不符`（`unit_equivalence FAR = 37.5%`）。
   - Run 4 改为先引证据并计算、最后再写结论后，**`unit_equivalence FAR` 立刻清零至 `0.00%`**、`EvID = 100.0%`！
2. **坑二：互斥字面前缀锁死（Template-Prefix Lock-In）**
   - Run 4 为了先算后判，把 Step 2 写成了两个互斥字面前缀：`2. 官方[E*]载明：`（3 类）vs `2. 遍历官方条款`（仅 `Unverifiable` 1 类）。1-epoch SFT 后，模型在 Step 2 处形成 99.9% 路径锁定（`entropy` 骤降至 `0.00095`），未见品牌上全部走 `2. 官方[E*]` 分支，导致 `Unverifiable` 退回 `0/60`，二阶段 GRPO 连续命中 `frac_reward_zero_std = 1.0` 无法翻盘。
- **CoT 冷启动模板黄金三原则**：
  1. **永远 Compute-Before-Conclude**（先抽取数字/换算/比对，最后一行才吐判决词）；
  2. **所有类别共享完全相同的中性引导前缀**（如统一以 `2. 检索官方事实基准：` 开头，严禁按标签硬分叉前缀）；
  3. **冷启动验收三门槛**：进 GRPO 前，验证集 4 类召回必须全部 `≥ 60%`、策略 token 熵 `≥ 0.03`、`T=1.0` 采样 `frac_reward_zero_std < 0.5`。

### 经验 10：共享卡 GRPO 显存调优（`bs=8` 46 GB → `bs=4, accum=8` 25.8 GB）
- **实测坑**：GRPO 日志里的 `torch.cuda.max_memory_allocated()` 仅显示 24.4 GB，但 PyTorch 缓存分配器实际向 OS 申请的 `nvidia-smi` 常驻显存在 `per_device_train_batch_size=8, grad_accum=4` 下会顶到 **46.0 GB**，在剩余 39 GB 的共享卡上直接 OOM。
- **无损解法**：切为 `per_device_train_batch_size=4, gradient_accumulation_steps=8`（保持等价 32 rollout/step、完全相同的数学梯度），反向激活峰值显存压至 **~25.8 GB**，在共享 4090 上留足 13 GB 安全裕度。

---

## 五、vLLM 生产部署与压测调参

### 经验 11：解开 CUDA Graph 与 Triton 编译限制，吞吐白捡 +47.8%
- **排障现场**：vLLM 0.17.1 开启 `xgrammar` Guided JSON 或 CUDA Graph 时，Triton JIT 编译 `apply_token_bitmask_inplace_kernel` 报错缺 `/usr/include/python3.12/Python.h`。
- **无 root 一行解法**：`uv python install 3.12` 在用户目录拉取带完整头文件的独立 CPython，将 `include/python3.12` 写入 `C_INCLUDE_PATH` / `CPLUS_INCLUDE_PATH` 即可秒通。解锁 CUDA Graph 后，`7B FP8` 在 `c=16` 从 `581.6 TPS` 飙升至 **`859.4 TPS（+47.8%）`**，`c=64` 达 **`2,348.7 TPS`**。

### 经验 12：Guided Decoding、FP8 KV Cache 与 `TP` vs `DP` 的三条线上铁律
1. **Guided JSON（`xgrammar`）只做兜底，不做全量常驻**：
   - 它能把坍缩的 Pure DPO JSON 合法率从 `29.58%` 救到 `96.67%`（F1 `+58.74 pp`），但对已对齐到 100% 合法的 `DoRA+RPO`，全量开启会让 `c=64` 高并发 Goodput 从 **`100.0%` 跌至 `81.7%`**（TTFT P95 `173 → 232 ms` 击穿 SLA）并轻微损伤 F1（`-0.83 pp`）。最优架构：**无约束快路径 + 解析失败时单条回退 Guided JSON 重试**。
2. **Qwen2.5 严禁裸开 `--kv-cache-dtype fp8`**：
   - Qwen2.5 存在显著 K/V Outlier，不带校准尺度（默认 `scale=1.0`）直接量到 FP8 E4M3 会截断溢出，输出 **0.0% 乱码**；且在无 `nvcc` 节点上 FlashInfer 无法编译、`TRITON_ATTN` 暂不支持 `--calculate-kv-scales`。无离线静态校准时，**W8A8 FP8 权重 + BF16 KV Cache + APC** 是 4090 最优甜点（显存仅 17.4 GB、零掉点、APC 命中 98.74%）。
3. **7B 中小模型在 PCIe 多卡上坚决选 `2×DP` 而非 `TP=2`**：
   - `c ≤ 4` 极低并发时，`TP=2` 利用双卡显存带宽把单流 TPOT 压到 **`9.88 ms`**（单卡 `15.17 ms`）；
   - 一旦并发 `c ≥ 16`，无 NVLink 的 PCIe AllReduce 通信墙 + 共享卡木桶效应爆发：`c=32` 时 `TP=2` 吞吐（`1,382 TPS`）甚至**低于单卡**（`1,508 TPS`）；`c=64` 时 `2×DP` Goodput RPS 为 `TP=2` 的 **`2.02×`**（`64.1` vs `31.7`），`c=128` 更是达到 **`6.26×`**（`58.8` vs `9.4`，`3,156` vs `1,866 TPS`）！

---

## 六、实习 / 正职一线炼丹速查表（遇到异常立刻查这张表）

| 观测到的异常现象 | 第一排查指标 | 根因定位 | 立即执行的调参动作 |
|---|---|---|---|
| 测试集分数虚高、换新数据暴跌 | 无上下文 Claim-Only F1 | 句式/槽位模板泄漏 | 构造同声明反事实分组 + 打乱证据编号顺序 |
| DPO `rewards/accuracies=100%` 但线上输出破损 | **`logps/chosen`**（若 < `-5`） | Chosen-Likelihood Displacement | 改 `RPO (loss_type=[sigmoid, sft])`、LR 减半、减至 1 epoch、统一正负 JSON 空格 |
| GRPO 早期 loss/grad 剧烈震荡 | `grad_norm` (>5)、`kl` 尖峰 | 标准 GRPO 除以极小组内方差 | 切 `loss_type=dr_grpo, scale_rewards=none`，并将 LR 适度调为 ~`1.5e-5~2e-5` |
| GRPO 训了半天某类召回卡死在 0~20% | `frac_reward_zero_std` (>0.5) + 混淆矩阵 | 零先验探索饥饿或冷启动前缀锁死 | 升 `temperature (1.1~1.2)`、降 `beta (0.01)`、开 `num_iterations=2 + epsilon_high=0.28`；若仍锁死，改用共享中性前缀的 0.5~1 epoch 冷启动 |
| RLVR 后通用问答/JSON 抽取退化 | `Retention` 分项 `json_extraction` | `<think>` 格式过泛化 | 在冷启动与 RL 阶段混入 10%~15% 无 `<think>` 通用回放 |
| `<think>` 里推理自相矛盾 | 错例 `<think>` 文本 | 先输出结论词再做算术/核对 | 重排冷启动 CoT 为 **Compute-Before-Conclude** |
| vLLM 裸开 FP8 KV Cache 吐重复乱码 | 抽检 3 条 `raw_output` | Qwen2.5 K/V Outlier 未校准截断 | 回退 BF16 KV Cache（或离线校准静态 KV scales + FlashInfer） |
| 并发拉高后 Guided JSON / `TP=2` 尾延迟爆炸 | `Goodput %`、`TTFT P95` | FSM CPU 掩码瓶颈 / PCIe AllReduce 墙 | Guided JSON 改“失败兜底”；7B 模型切 **多副本 DP + 品牌亲和路由（保 APC 命中）** |
