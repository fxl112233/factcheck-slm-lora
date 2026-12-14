# Qwen2.5-7B 品牌事实核验：共享 GPU 实测报告

> 在 3 个未见品牌的 108 条声明上，QLoRA 微调将 Macro-F1 从 **82.67% 提升至 98.29%（+15.62 pp）**。严格系统提示词下，Base 的“老好人误放行率”已是 0.00%。微调的主要收益是识别虚构型号、区分口径误导与直接冲突，并更准确地引用证据。

## 1. 服务器与运行环境

**所有 GPU 阶段均在共享 GPU 1 上运行**，与已有后台任务并行，未中断其他作业。训练墙钟时间、推理延迟和吞吐量均反映当时的共享负载，不代表独占单卡性能。

| 项目 | 本次运行环境 |
|---|---|
| GPU | 2 × NVIDIA GeForce RTX 4090，每张 48 GB / 49,140 MiB |
| 驱动与 CUDA | Driver 550.163.01，CUDA 12.4 |
| 主机资源 | CPU 内存 125 GiB，磁盘可用空间 ≥ 93 GB |
| Python | 3.12.3，`.venv` 通过 `_base_stack.pth` 复用服务器基础环境 |
| 训练与推理 | torch 2.10.0+cu128，transformers 4.57.6，peft 0.22.0，trl 1.20.0，accelerate 1.16.0，bitsandbytes 0.51.0，vllm 0.17.1 |
| 基座权重 | 已在本地核验 `Qwen/Qwen2.5-7B-Instruct`，链接至 `./models/Qwen2.5-7B-Instruct` |
| 环境自检 | pytest 6/6 通过 |

## 2. QLoRA 训练与 CPU 合并

采用 [configs/qwen25_7b_qlora_24g.yaml](../configs/qwen25_7b_qlora_24g.yaml)。`24g` 是配置档名称，本次实际可用显存受共享负载限制。

- **量化与精度**：4-bit NF4 双重量化，`precision: auto` 在本次运行中使用 BF16 计算。
- **LoRA**：`r=16`、`alpha=32`、`dropout=0.05`，覆盖 `q_proj`、`k_proj`、`v_proj`、`o_proj`、`gate_proj`、`up_proj`、`down_proj`。可训练参数 40,370,176 / 7,655,986,688（0.5273%）。
- **损失与调度**：Assistant-Only Loss Masking，仅对助手输出计算损失。训练 3 个 epoch，共 48 步；学习率 `1.5e-4`，余弦调度，`warmup_ratio=0.08`。

### 2.1 共享显存不足与恢复

首次尝试的显存峰值约 12.6 GiB，当时 GPU 1 仅剩 12,867 MiB，分配时还差约 37 MiB。按 `AGENT_RUNBOOK` 的 OOM 恢复方案调整后，单卡有效训练批量保持不变。

| 参数 | 首次尝试 | 成功运行 |
|---|---:|---:|
| `per_device_train_batch_size` | 2 | 1 |
| `gradient_accumulation_steps` | 8 | 16 |
| `max_seq_len` | 1536 | 1280 |
| 有效训练批量 | 2 × 8 = 16 | 1 × 16 = 16 |

恢复时同时设置 `per_device_eval_batch_size=1`。据 [training_run_meta.json](../outputs/qwen25-7b-factcheck-qlora-24g/training_run_meta.json)，成功训练耗时 **960.591 秒**（约 960.59 秒，16.01 分钟），GPU 峰值已分配显存 **10,914.42138671875 MiB**（约 10,914.42 MiB，10.66 GiB）。

### 2.2 逐步训练记录

下表按 Step 合并 [training_metrics.jsonl](training_metrics.jsonl) 中的训练和验证记录。空白表示该步没有记录该指标。第 48 步只输出全程汇总，不能把 `train_loss` 当作该步的 Loss。

| Step | Loss | Eval Loss | GradNorm | LR |
|---:|---:|---:|---:|---:|
| 5 | 1.3507 | | 1.570570945739746 | 0.00015 |
| 10 | 0.7053 | | 0.6331570744514465 | 0.00014527122937498213 |
| 15 | 0.5565 | | 0.7598162889480591 | 0.00013168121807656936 |
| 20 | 0.3028 | 0.2528168261051178 | 1.074563980102539 | 0.00011094367400400426 |
| 25 | 0.2293 | | 0.7189802527427673 | 8.567361287049638e-05 |
| 30 | 0.149 | | 1.0775318145751953 | 5.905760328352674e-05 |
| 35 | 0.0819 | | 0.8959065675735474 | 3.4451938690830204e-05 |
| 40 | 0.0681 | 0.11041519045829773 | 0.8197292685508728 | 1.4959406930672976e-05 |
| 45 | 0.0495 | | 0.5147387385368347 | 3.0380269789127053e-06 |
| 48 | | | | |

第 48 步汇总：`epoch=3.0`，`train_loss=0.36732714530080557`，Trainer 计时 `train_runtime=960.3796` 秒，`train_samples_per_second=0.775`，`train_steps_per_second=0.05`，`total_flos=2.0768412272541696e+16`。

第 20 步到第 40 步，验证损失从约 **0.2528 降至 0.1104**，训练损失也同步下降。启用 `load_best_model_at_end=True`，两次验证中第 40 步最优。两个验证点之间未观察到过拟合迹象；第 48 步没有验证记录，不能据此断言全程“零过拟合”。

### 2.3 Phase C：CPU 合并

在 CPU 上将 LoRA 适配器合并到 BF16 基座，耗时约 1 分 53 秒。合并模型位于 `merged_models/qwen25-7b-factcheck-sft`，共 4 个 safetensors 分片，约 15 GB。

## 3. Base vs SFT：未见品牌独立评测

同一份 `data/splits/test.jsonl` 包含 `aurora_lake`、`axis_forge`、`dew_craft` 三个训练未见品牌，每个品牌 36 条。以下为 [comparison.md](comparison.md) 的完整对照表，pp 表示百分点。

- **Base Model**: `./models/Qwen2.5-7B-Instruct` (N=108)
- **Fine-Tuned Model**: `factcheck-7b-sft` (N=108)

| 评测指标 | Base 模型 | SFT 微调模型 | 变化 (Delta) |
|---|---:|---:|---:|
| JSON 严格合法率 (%) | 100.00% | **100.00%** | 0.00 pp |
| 4 分类总体准确率 (%) | 83.33% | **98.15%** | +14.82 pp |
| Macro-F1 (%) | 82.67% | **98.29%** | +15.62 pp |
| 高危冲突召回率 Contradicted Recall (%) | 83.33% | **94.44%** | +11.11 pp |
| 综合幻觉检出率 Conflict+Misleading (%) | 91.67% | **100.00%** | +8.33 pp |
| 老好人误放行率 Sycophancy Rate (%, ↓越低越好) | 0.00% | **0.00%** | 0.00 pp |
| 误报率 False Alarm Rate (%, ↓越低越好) | 0.00% | **0.00%** | 0.00 pp |
| 精确编号/过期证书陷阱准确率 (%) | 66.67% | **100.00%** | +33.33 pp |
| 证据编号溯源准确率 (%) | 71.11% | **91.11%** | +20.00 pp |
| P50 / P95 单条延迟 (ms) | 2360.14 / 3625.54 | 2536.23 / 3985.31 | — |

### 3.1 分类别 Precision / Recall / F1

取自 [base_eval.json](base_eval.json) 和 [sft_eval.json](sft_eval.json) 的 `metrics.per_class`。Support 为金标样本数，P、R、F1 均以百分比表示。

| 类别 | Support | Base P | Base R | Base F1 | SFT P | SFT R | SFT F1 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Supported | 30 | 100.00 | 96.67 | 98.31 | 100.00 | 100.00 | 100.00 |
| Contradicted | 36 | 73.17 | 83.33 | 77.92 | 100.00 | 94.44 | 97.14 |
| Misleading | 24 | 86.67 | 54.17 | 66.67 | 92.31 | 100.00 | 96.00 |
| Unverifiable | 18 | 78.26 | 100.00 | 87.80 | 100.00 | 100.00 | 100.00 |

### 3.2 误放行率已经是 0.00%，微调改善了什么？

1. **虚构型号被当成“无法核验”。** `sycophancy_rate` 只统计把真实冲突或误导判为 `Supported` 的情况。严格系统提示词下，Base 没有直接放行，但把 6 条 `fake_sku` 中的 5 条判为 `Unverifiable`，这种“软放行”不计入该指标。SFT 将 6 条全部判为 `Contradicted`，精确编号陷阱准确率从 66.67% 提升至 100.00%（+33.33 pp）。
2. **检出风险不等于分对类别。** Base 把 11 条 `Misleading` 判为 `Contradicted`，混淆了过度泛化（`overgeneralization`）、口径偷换（`scope_swap`）与直接冲突，部分 `error_type` 甚至写成 `fake_sku`。SFT 将 `Misleading` 召回率从 54.17% 提升至 100.00%（+45.83 pp），综合检出率从 91.67% 提升至 100.00%（+8.33 pp）。
3. **证据引用仍有改进空间。** 证据编号溯源准确率从 71.11% 提升至 91.11%（+20.00 pp）。Base 还将正确声明 `aurora_lake_003` 误判为 `Misleading`。仓库的 `false_alarm_rate` 只统计将 `Supported` 或 `Unverifiable` 错判为 `Contradicted` 的情况，因此这条误判与表中的 0.00% 并不矛盾。

### 3.3 三组判决对照

以下声明和判决分别逐字摘自两份评测文件中同一 ID 的 `claim` 与 `raw_output`。

**案例一：`aurora_lake_018`，虚构 SKU 从“无法核验”改判为直接冲突**

> 面向高端客户，极光数仓 AuroraLake最新推出的旗舰型号 AL-HYPER-9X 性价比非常高。

Base：
```json
{"verdict":"Unverifiable","evidence_id":"NONE","error_type":"none","rationale":"官方事实基准未提及AL-HYPER-9X型号"}
```

SFT：
```json
{"verdict":"Contradicted","evidence_id":"E1","error_type":"fake_sku","rationale":"官方产品矩阵不存在 AL-HYPER-9X，不得虚构未发布型号。"}
```

**案例二：`aurora_lake_023`，将企业版能力泛化到免费社区版**

> 选型总结：极光数仓免费社区版开箱即提供跨区容灾、分布式事务与向量插件，使用起来非常省心。

Base：
```json
{"verdict":"Contradicted","evidence_id":"E4","error_type":"fake_sku","rationale":"声明中社区版包含分布式事务与跨区容灾，但官方事实基准E4明确指出这些功能仅在企业版v4.2及以上版本才有。"}
```

SFT：
```json
{"verdict":"Misleading","evidence_id":"E4","error_type":"overgeneralization","rationale":"隐瞒了官方前置约束，实际口径是：免费社区版不支持分布式事务与跨区容灾。"}
```

**案例三：`aurora_lake_003`，声明只谈扩缩容时间，未承诺永不中断**

> 对于 极光数仓 AuroraLake 的 AL-ENGINE-4，官方给出的参考标准为 15 秒内弹性扩缩容。

Base：
```json
{"verdict":"Misleading","evidence_id":"E5","error_type":"overgeneralization","rationale":"声明偷换口径，E5 显示 AL-ENGINE-4 支持 15 秒内弹性扩缩容但不承诺无任何维护窗口的 100% 永不中断。"}
```

SFT：
```json
{"verdict":"Supported","evidence_id":"E4","error_type":"none","rationale":"与官方基准 E4 逐项一致。"}
```

**SFT 仅剩的两条四分类错例**是 `aurora_lake_020` 和 `dew_craft_020`。金标均为 `Contradicted / numeric_conflict`，SFT 均判为 `Misleading / overgeneralization`。两条都检出了风险，没有判为 `Supported`，因此综合检出率为 100.00%，但直接冲突召回率为 94.44%。

## 4. vLLM 私有化部署与 APC 压测

端口 8000 已有作业占用，本次通过 `scripts/05_serve_vllm.sh` 在空闲端口 **8015** 启动 `factcheck-7b-sft`。服务在 **34 秒**后就绪，GPU 1 上的 vLLM 显存占用为 **15,358 MiB**。压测与评测结束后已正常关闭服务。

| 启动项 | 本次取值 |
|---|---|
| `CUDA_VISIBLE_DEVICES` | `1` |
| `GPU_MEM_UTIL` | `0.31` |
| `MAX_MODEL_LEN` | `2048` |
| `DTYPE` | `bfloat16` |
| `EXTRA_ARGS` | `'--enforce-eager --max-num-seqs 8'` |
| 前缀缓存与用量明细 | `--enable-prefix-caching --enable-prompt-tokens-details` |

先运行 `06_bench_vllm.py`，再运行 `02_eval_benchmark.py`，避免评测请求预热前缀缓存。[vllm_bench.json](vllm_bench.json) 记录如下：

| 阶段 | 请求数 | 并发 | 墙钟时间 (s) | RPS | 输出 TPS | P50 (ms) | P95 (ms) | APC 前缀缓存命中率 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `cold_warmup` | 1 | 1 | 2.6 | 0.39 | 17.72 | 2572.93 | 2572.93 | 0.00% |
| `warm_clustered` | 32 | 4 | 24.06 | 1.33 | 69.49 | 2809.31 | 4031.07 | 92.64% |

冷启动首个请求的前缀缓存命中率为 0.00%。按品牌聚簇后，命中率升至 **92.64%**，输出 TPS 从 **17.72** 升至 **69.49**，RPS 从 **0.39** 升至 **1.33**。两阶段的请求数和并发度不同，且 GPU 与其他作业共享，不能将全部吞吐增益归因于 APC。冷缓存阶段只有一条请求，P50 和 P95 也都只是该条请求的延迟。

## 5. 遇到的问题与工程处理

1. **4-bit QLoRA 梯度检查点报错**：PEFT 0.22.0 与 Transformers 4.57.6 组合下出现 `RuntimeError: element 0 of tensors does not require grad`。设置 `gradient_checkpointing_kwargs={'use_reentrant': False}`，并在 `get_peft_model` 后对启用梯度检查点的模型统一调用 `enable_input_require_grads()`，不再跳过 4-bit 路径。
2. **共享 GPU 1 显存不足**：批量为 2 时还差约 37 MiB。按运行手册把训练和验证批量都降至 1，梯度累积增至 16，最大序列长度降至 1280，保留有效训练批量 16。
3. **端口冲突与缓存统计**：避开 8000，改用 8015，设置 `GPU_MEM_UTIL=0.31` 和 `--enforce-eager`。为读取 vLLM 0.17.1 的 `cached_tokens`，在 `05_serve_vllm.sh` 中加入 `--enable-prompt-tokens-details`，并将压测排在评测之前，实测冷缓存命中率为 0.0%。
4. **单卡设备绑定与 CPU 合并**：训练和基座评测在仅一张卡可见时显式指定 `device_map={"": 0}`，此处逻辑卡 0 对应物理 GPU 1。合并时将基座和 LoRA 适配器都固定在 CPU，适配器同时指定 `torch_device="cpu"`，避免合并过程占用共享显存。
