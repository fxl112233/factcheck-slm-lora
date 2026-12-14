"""Anti-Leakage Clean-Room Dataset Pipeline for Anti-Sycophancy Fact-Checking SLM SFT.

Key ML data-engineering invariants:
1. 100% clean-room fictional multi-industry brands (10 brands across Cloud, F&B, Optics,
   CPaaS, Energy, BioMed, Security, Robotics, Beverages, Data Infra) — zero proprietary data.
2. Strict Group Hold-Out Splitting by `brand_code`: `test.jsonl` consists EXCLUSIVELY of
   3 brands never seen in `train.jsonl` or `val.jsonl`, measuring true generalization rather
   than memorization of brand parameters.
3. Exact SHA-256 + Character 3-gram Jaccard near-duplicate filtering prior to splitting.
4. General-instruction replay mix (~15% in `train.jsonl` only) to prevent catastrophic
   forgetting of general instruction-following and strict JSON formatting.
5. Optional Teacher-Distillation expansion (`--teacher-base-url`) with programmatic JSON
   and label-consistency rejection sampling.
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from factcheck_slm.schema import FactCheckVerdict, format_chat_messages


@dataclass(frozen=True)
class BrandProfile:
    brand_code: str
    brand_name: str
    industry: str
    split_group: str  # "train" | "val" | "test"
    facts: tuple[tuple[str, str], ...]  # (evidence_id, verified_fact_text)
    specs: dict[str, Any]


BRAND_CATALOG: tuple[BrandProfile, ...] = (
    # ── TRAIN GROUP (6 brands) ───────────────────────────────────────
    BrandProfile(
        brand_code="nebula_cloud",
        brand_name="星云智算 NebulaCloud",
        industry="AI算力云",
        split_group="train",
        facts=(
            ("E1", "主力推理机型 NC-H20-8X 配置 8×96GB 显存（768GB）与 400Gbps RoCEv2，官方目录价 68,000 元/节点/月。"),
            ("E2", "微调机型 NC-A800-8X 配置 8×80GB 显存，目录价 82,000 元/节点/月；边缘机型 NC-Edge-L40 目录价 24,500 元/节点/月。"),
            ("E3", "现行有效合规认证为 ISO-27001-NC-2026（有效期至 2029-03-31）与等保三级备案 MLPS-3-BJ-202509；旧版证书 ISO-27001-NC-2023 已于 2026-03-31 废止，不得再引用。"),
            ("E4", "月度服务可用性协议为 SLA-99.95%（月均不可用不超过 21.6 分钟），未达标按 10%/25%/50% 阶梯赔付代金券，不作 100% 零宕机承诺。"),
            ("E5", "支持企业实名后申请 7 天单卡开发者体验配额，正式集群按月或按小时计费，无永久免费集群方案。"),
        ),
        specs={
            "sku": "NC-H20-8X",
            "fake_sku": "NC-H900-Ultra",
            "metric_name": "网络互联带宽",
            "true_val": "400Gbps",
            "inflated_val": "1600Gbps",
            "deflated_val": "100Gbps",
            "price_true": "68,000 元/节点/月",
            "price_wrong": "38,000 元/节点/月",
            "valid_id": "ISO-27001-NC-2026",
            "expired_id": "ISO-27001-NC-2023",
            "sla_true": "SLA-99.95%",
            "sla_fake": "100% 零宕机",
            "scope_narrow": "企业实名 7 天单卡开发者体验配额",
            "scope_over": "所有注册用户永久免费使用多卡正式集群",
            "uncovered": [
                "星云智算计划于明年在新加坡新建第二座液冷数据中心",
                "星云智算技术支持团队支持粤语和日语工单回复",
                "星云智算官网提供在线 TCO 算力对比计算器工具",
            ],
        },
    ),
    BrandProfile(
        brand_code="luma_brew",
        brand_name="鹿鸣咖啡 LumaBrew",
        industry="精品冷萃消费品",
        split_group="train",
        facts=(
            ("E1", "采用 4°C 低温 14 小时慢萃与氮气锁鲜工艺，全程 0-4°C 冷藏保存。"),
            ("E2", "招牌黑咖 LB-CB-01 为 0 糖 0 脂配方（250ml 单瓶 18 元，保质期 45 天）；燕麦拿铁 LB-OL-02 含燕麦天然糖分 6.4g/瓶（单瓶 22 元，保质期 30 天）。"),
            ("E3", "持有食品生产许可证 SC10631011500921；第三方检测报告 LAB-LB-2026-041 显示每瓶 LB-CB-01 咖啡因约 145mg；旧版报告 LAB-LB-2024-009 已过期停用。"),
            ("E4", "目前依托顺丰冷链覆盖北上广深杭等 28 个核心城市次日达（每日 16:00 截单），偏远地区暂不支持冷链直达。"),
            ("E5", "产品为普通即饮咖啡，不做任何减肥、燃脂或医疗保健功效宣称。"),
        ),
        specs={
            "sku": "LB-CB-01",
            "fake_sku": "LB-PRO-99",
            "metric_name": "单瓶咖啡因含量",
            "true_val": "145mg",
            "inflated_val": "320mg",
            "deflated_val": "45mg",
            "price_true": "18 元/瓶",
            "price_wrong": "9.9 元/瓶",
            "valid_id": "LAB-LB-2026-041",
            "expired_id": "LAB-LB-2024-009",
            "sla_true": "28 个核心城市顺丰冷链次日达",
            "sla_fake": "全国所有省市次日达",
            "scope_narrow": "仅 LB-CB-01 黑咖为 0 糖 0 脂，LB-OL-02 含燕麦天然糖 6.4g/瓶",
            "scope_over": "鹿鸣咖啡全系列产品均实现 0 糖 0 脂",
            "uncovered": [
                "鹿鸣咖啡上海旗舰快闪店周末营业至晚上十点",
                "鹿鸣咖啡会员小程序支持积分兑换环保帆布袋",
                "鹿鸣咖啡计划推出挂耳手冲联名礼盒",
            ],
        },
    ),
    BrandProfile(
        brand_code="lumina_optics",
        brand_name="精曜光机 LuminaOptics",
        industry="精密光学位移台",
        split_group="train",
        facts=(
            ("E1", "直驱旋转位移台 LO-ROT-540 最高转速 540°/s，光栅编码器分辨率 0.34μrad，闭环最小增量步距 100μrad。"),
            ("E2", "X 轴直线位移台 LO-LIN-200 行程 200mm，双向重复定位精度 ±0.5μm，标准交付周期 1–4 周。"),
            ("E3", "质量体系认证编号 ISO-9001-LO-2026（有效至 2028-12）；旧版编号 ISO-9001-LO-2022 已废止。"),
            ("E4", "洁净室版本 LO-LIN-200-CL 满足 ISO Class 5 等级，仅限标准行程 200mm 型号选配，不含超长定制台。"),
            ("E5", "支持 EtherCAT 与 RS-485 运动控制器接口，整机质保 24 个月。"),
        ),
        specs={
            "sku": "LO-ROT-540",
            "fake_sku": "LO-ROT-9900X",
            "metric_name": "最高转速",
            "true_val": "540°/s",
            "inflated_val": "1200°/s",
            "deflated_val": "180°/s",
            "price_true": "交付周期 1–4 周",
            "price_wrong": "交付周期 8–12 周",
            "valid_id": "ISO-9001-LO-2026",
            "expired_id": "ISO-9001-LO-2022",
            "sla_true": "光栅分辨率 0.34μrad、闭环最小步距 100μrad",
            "sla_fake": "光栅分辨率为 100μrad",
            "scope_narrow": "仅标准 200mm 行程款支持 ISO Class 5 洁净室选配",
            "scope_over": "全系所有定制及标准位移台均默认达到 ISO Class 5 洁净室等级",
            "uncovered": [
                "精曜光机在苏州工业园设有联合光学检测实验室",
                "精曜光机支持为高校课题组提供分期采购方案",
                "精曜光机年度客户交流会将于秋季举办",
            ],
        },
    ),
    BrandProfile(
        brand_code="ocean_relay",
        brand_name="瀚海云讯 OceanRelay",
        industry="出海云通信CPaaS",
        split_group="train",
        facts=(
            ("E1", "全球短信网络覆盖 190+ 国家和地区，拥有 100+ 运营商直连通道与 500+ 合作聚合资源。"),
            ("E2", "网关接口 OR-API-V3 支持 HTTP/HTTPS 与 SMPP 3.4 协议，核心集群可用性 SLA-99.90%。"),
            ("E3", "持有国际信息安全认证 SOC2-OR-2026-5521；历史旧版审计报告 SOC2-OR-2023-1102 已过期废止。"),
            ("E4", "官方门户域名为 oceanrelay.cn，验证码短信模板按国家合规规则需提前 1–3 个工作日备案。"),
            ("E5", "官方从未披露“全球统一 99.8% 到达率”或“2 秒必达”等绝对指标，到达率受目的国运营商策略影响。"),
        ),
        specs={
            "sku": "OR-API-V3",
            "fake_sku": "OR-QUANTUM-V9",
            "metric_name": "运营商直连通道数",
            "true_val": "100+ 直连通道",
            "inflated_val": "800+ 直连通道",
            "deflated_val": "20 家直连通道",
            "price_true": "模板备案 1–3 个工作日",
            "price_wrong": "模板备案需 15 个工作日",
            "valid_id": "SOC2-OR-2026-5521",
            "expired_id": "SOC2-OR-2023-1102",
            "sla_true": "官方域名 oceanrelay.cn",
            "sla_fake": "官方域名 oceanrelay-global.com 且承诺 99.8% 必达",
            "scope_narrow": "100+ 运营商直连通道，另有 500+ 为合作聚合资源",
            "scope_over": "瀚海云讯在全球拥有 500+ 运营商一手直连通道",
            "uncovered": [
                "瀚海云讯已上线 WhatsApp 模板可视化拖拽编辑器",
                "瀚海云讯在新加坡和迪拜设有本地商务办事处",
                "瀚海云讯支持按季度结算大客户阶梯返点",
            ],
        },
    ),
    BrandProfile(
        brand_code="granite_grid",
        brand_name="磐石智储 GraniteGrid",
        industry="工商业储能",
        split_group="train",
        facts=(
            ("E1", "液冷储能一体柜 GG-ESS-261 额定容量 261kWh，额定功率 125kW，系统循环寿命 8,000 次（90% DoD）。"),
            ("E2", "集装箱式电站 GG-CONT-5000 容量 5MWh，防护等级 IP55，工作环境温度 -25°C 至 50°C。"),
            ("E3", "通过消防安全认证 UL-9540A-GG-2026 与国标测试 GB-36276-GG26；旧版证书 UL-9540A-GG-2022 已到期失效。"),
            ("E4", "整机提供 5 年标准质保，电芯衰减质保仅限按官方 BMS 策略运行且年等效循环 ≤ 600 次的工况。"),
            ("E5", "支持峰谷套利与需量管理模式，标配双级 Pack 级全氟己酮消防抑制。"),
        ),
        specs={
            "sku": "GG-ESS-261",
            "fake_sku": "GG-MEGA-999",
            "metric_name": "额定容量",
            "true_val": "261kWh",
            "inflated_val": "520kWh",
            "deflated_val": "100kWh",
            "price_true": "系统循环寿命 8,000 次",
            "price_wrong": "系统循环寿命 15,000 次",
            "valid_id": "UL-9540A-GG-2026",
            "expired_id": "UL-9540A-GG-2022",
            "sla_true": "防护等级 IP55",
            "sla_fake": "防护等级 IP68 支持水下运行",
            "scope_narrow": "电芯衰减质保需满足年等效循环 ≤ 600 次及官方 BMS 策略",
            "scope_over": "磐石智储对任何工况无条件提供电芯衰减质保",
            "uncovered": [
                "磐石智储计划与某省属能源集团共建共享储能示范站",
                "磐石智储云端监控 App 支持微信小程序告警推送",
                "磐石智储提供融资租赁金融合作渠道",
            ],
        },
    ),
    BrandProfile(
        brand_code="verda_bio",
        brand_name="青禾生物 VerdaBio",
        industry="生命科学仪器",
        split_group="train",
        facts=(
            ("E1", "全自动核酸提取仪 VB-EXT-96 单次通量 96 样本，单轮提取耗时 18 分钟，孔间温控精度 ±0.3°C。"),
            ("E2", "配套磁珠法试剂盒 VB-KIT-DNA 室温（15–25°C）稳定保存 12 个月，目录价 1,680 元/盒（96 测试）。"),
            ("E3", "医疗器械备案凭证编号 NMPA-VB-2026-0812；旧版备案号 NMPA-VB-2021-0104 已注销废止。"),
            ("E4", "仅适用于科研及体外诊断前处理阶段，不直接输出临床疾病诊断结论。"),
            ("E5", "仪器标配紫外消毒与 HEPA 过滤模块，噪声低于 58dB。"),
        ),
        specs={
            "sku": "VB-EXT-96",
            "fake_sku": "VB-EXT-384PRO",
            "metric_name": "单次样本通量",
            "true_val": "96 样本",
            "inflated_val": "384 样本",
            "deflated_val": "24 样本",
            "price_true": "1,680 元/盒",
            "price_wrong": "680 元/盒",
            "valid_id": "NMPA-VB-2026-0812",
            "expired_id": "NMPA-VB-2021-0104",
            "sla_true": "单轮提取耗时 18 分钟",
            "sla_fake": "单轮提取仅需 3 分钟",
            "scope_narrow": "仅用于科研与体外诊断前处理，不直接输出临床诊断结论",
            "scope_over": "VB-EXT-96 可直接自动出具临床肿瘤确诊报告",
            "uncovered": [
                "青禾生物在武汉光谷建有 5000 平米 GMP 试剂生产基地",
                "青禾生物提供 24 小时冷链应急耗材调拨服务",
                "青禾生物每年赞助全国分子诊断学术年会",
            ],
        },
    ),
    # ── VAL GROUP (1 unseen brand) ───────────────────────────────────
    BrandProfile(
        brand_code="aegis_sec",
        brand_name="灵盾安服 AegisSec",
        industry="企业零信任安全",
        split_group="val",
        facts=(
            ("E1", "零信任网关 AS-ZTNA-500 单节点并发连接数 50,000，吞吐量 10Gbps，支持国密 SM2/SM3/SM4 算法。"),
            ("E2", "旗舰版年订阅目录价 120,000 元/年（含 500 终端授权），增购终端 180 元/终端/年。"),
            ("E3", "持有商密型号证书 GM-AS-2026-033 与 ISO-27001-AS-2026；旧版证书 GM-AS-2022-007 已到期失效。"),
            ("E4", "支持私有化部署与混合云架构，但硬件密码卡加速模块仅限物理机版 AS-ZTNA-500H 选配，纯软件虚拟机版不含。"),
            ("E5", "提供 7×12 小时标准工单响应（P1 故障 30 分钟响应），7×24 小时专属驻场需额外购买尊享服务包。"),
        ),
        specs={
            "sku": "AS-ZTNA-500",
            "fake_sku": "AS-ZTNA-9000",
            "metric_name": "单节点吞吐量",
            "true_val": "10Gbps",
            "inflated_val": "100Gbps",
            "deflated_val": "1Gbps",
            "price_true": "120,000 元/年",
            "price_wrong": "45,000 元/年",
            "valid_id": "GM-AS-2026-033",
            "expired_id": "GM-AS-2022-007",
            "sla_true": "标准版 7×12 小时响应，7×24 需另购尊享包",
            "sla_fake": "所有版本默认免费赠送 7×24 小时专属驻场工程师",
            "scope_narrow": "硬件密码卡仅限物理机版 AS-ZTNA-500H 选配",
            "scope_over": "灵盾安服所有软件虚拟机版与物理机版均内置硬件密码卡",
            "uncovered": [
                "灵盾安服已入选华北某能源央企安全集采名录",
                "灵盾安服研发团队规模超过 200 人",
                "灵盾安服计划推出鸿蒙桌面端零信任客户端",
            ],
        },
    ),
    # ── TEST GROUP (3 COMPLETELY UNSEEN BRANDS — STRICT HOLD-OUT!) ───
    BrandProfile(
        brand_code="axis_forge",
        brand_name="天枢智造 AxisForge",
        industry="工业协作机器人",
        split_group="test",
        facts=(
            ("E1", "六轴协作机器人 AF-CR12 额定负载 12kg，工作半径 1,300mm，重复定位精度 ±0.03mm。"),
            ("E2", "重型码垛款 AF-PAL-25 额定负载 25kg，本体防护等级 IP65，标准交付周期 2–3 周。"),
            ("E3", "通过功能安全认证 ISO-13849-AF-2026（PL d / Cat.3）与 CE-AF-2026-901；旧版证书 CE-AF-2022-118 已过期不得沿用。"),
            ("E4", "内置力矩碰撞检测仅标配于 AF-CR12 系列，经济型焊接臂 AF-WELD-6 需额外选配外置力控传感器。"),
            ("E5", "支持 PROFINET、Modbus-TCP 与 EtherCAT 工业总线，整机官方质保 18 个月。"),
        ),
        specs={
            "sku": "AF-CR12",
            "fake_sku": "AF-CR50-HYPER",
            "metric_name": "额定负载",
            "true_val": "12kg",
            "inflated_val": "35kg",
            "deflated_val": "5kg",
            "price_true": "重复定位精度 ±0.03mm",
            "price_wrong": "重复定位精度 ±0.30mm",
            "valid_id": "CE-AF-2026-901",
            "expired_id": "CE-AF-2022-118",
            "sla_true": "标准交付周期 2–3 周、官方质保 18 个月",
            "sla_fake": "标准交付周期 10–12 周、质保 60 个月",
            "scope_narrow": "内置力矩碰撞检测仅标配于 AF-CR12，AF-WELD-6 需额外选配",
            "scope_over": "天枢智造全系机械臂（含 AF-WELD-6）均免费标配内置力矩碰撞检测",
            "uncovered": [
                "天枢智造在德国慕尼黑设有欧洲备件中心",
                "天枢智造支持使用 Python SDK 离线仿真示教",
                "天枢智造与某汽车零部件厂签署了年度框架协议",
            ],
        },
    ),
    BrandProfile(
        brand_code="dew_craft",
        brand_name="晨露轻饮 DewCraft",
        industry="植物草本饮品",
        split_group="test",
        facts=(
            ("E1", "无糖茉莉乌龙茶 DC-TEA-01 每瓶 500ml，0 糖 0 卡 0 脂肪，茶多酚含量 ≥ 420mg/kg，零售指导价 5.5 元/瓶。"),
            ("E2", "青柠电解质水 DC-ELE-02 每瓶含天然果葡糖 9.2g、钠 120mg、钾 55mg，零售指导价 6.0 元/瓶。"),
            ("E3", "持有食品生产许可证 SC10633011004428 与第三方营养检测报告 LAB-DC-2026-119；旧报告 LAB-DC-2023-015 已失效。"),
            ("E4", "采用无菌冷灌装工艺，常温保质期 9 个月；箱装次日达目前仅覆盖江浙沪皖粤 5 省核心仓储区。"),
            ("E5", "属于普通预包装饮料，严禁宣称降血压、助眠或治疗中暑等医疗功效。"),
        ),
        specs={
            "sku": "DC-TEA-01",
            "fake_sku": "DC-DETOX-88",
            "metric_name": "茶多酚含量",
            "true_val": "≥ 420mg/kg",
            "inflated_val": "≥ 1,500mg/kg",
            "deflated_val": "120mg/kg",
            "price_true": "5.5 元/瓶",
            "price_wrong": "12.0 元/瓶",
            "valid_id": "LAB-DC-2026-119",
            "expired_id": "LAB-DC-2023-015",
            "sla_true": "常温保质期 9 个月、5 省核心区次日达",
            "sla_fake": "保质期 24 个月且全国偏远山区次日达",
            "scope_narrow": "仅 DC-TEA-01 为 0 糖 0 卡，DC-ELE-02 每瓶含糖 9.2g",
            "scope_over": "晨露轻饮全系列饮料（含青柠电解质水）均为 0 糖 0 卡配方",
            "uncovered": [
                "晨露轻饮已入驻全国超过三千家便利店冰柜",
                "晨露轻饮瓶身采用 30% 再生 rPET 环保塑料",
                "晨露轻饮即将官宣网球运动员作为品牌代言人",
            ],
        },
    ),
    BrandProfile(
        brand_code="aurora_lake",
        brand_name="极光数仓 AuroraLake",
        industry="云原生分析型数据库",
        split_group="test",
        facts=(
            ("E1", "云原生湖仓引擎 AL-ENGINE-4 支持存算分离与 Parquet/Iceberg 原生读取，标准集群可用性 SLA-99.95%。"),
            ("E2", "按量计费计算单元（ACU）目录价 0.36 元/ACU·小时，对象存储压缩后单价 0.08 元/GB·月。"),
            ("E3", "持有金融级合规审计 SOC2-AL-2026-7710 与等保三级 MLPS-3-SH-202604；旧版报告 SOC2-AL-2023-2011 已废止。"),
            ("E4", "向量检索插件 AL-VEC 仅在企业版 v4.2 及以上可用，免费社区版不包含分布式事务与跨区容灾。"),
            ("E5", "支持 PostgreSQL 协议兼容与 15 秒内弹性扩缩容，不承诺无任何维护窗口的 100% 永不中断。"),
        ),
        specs={
            "sku": "AL-ENGINE-4",
            "fake_sku": "AL-HYPER-9X",
            "metric_name": "计算单元目录价",
            "true_val": "0.36 元/ACU·小时",
            "inflated_val": "1.20 元/ACU·小时",
            "deflated_val": "0.05 元/ACU·小时",
            "price_true": "15 秒内弹性扩缩容",
            "price_wrong": "扩容需要停机 30 分钟",
            "valid_id": "SOC2-AL-2026-7710",
            "expired_id": "SOC2-AL-2023-2011",
            "sla_true": "SLA-99.95%",
            "sla_fake": "100% 永不中断零维护窗口",
            "scope_narrow": "免费社区版不含分布式事务与跨区容灾，AL-VEC 仅企业版 v4.2+ 可用",
            "scope_over": "极光数仓免费社区版开箱即提供跨区容灾、分布式事务与向量插件",
            "uncovered": [
                "极光数仓官方社区论坛每周四晚举办架构师直播答疑",
                "极光数仓已在 GitHub 获得超过八千颗 Star",
                "极光数仓计划明年支持原生 Rust UDF 扩展",
            ],
        },
    ),
)

# General instruction-following replay samples (mixed ONLY into train.jsonl at ~15%
# to prevent catastrophic forgetting of general JSON/summarization/reasoning capabilities).
GENERAL_REPLAY_TEMPLATES: tuple[tuple[str, str, str], ...] = (
    (
        "你是严格遵循 JSON 输出格式的技术助手。",
        "将以下发布日志提炼为 JSON，包含 version 和 highlights（数组）：v2.4 新增并发连接池复用并修复了超长表格分页断行问题。",
        '{"version":"v2.4","highlights":["新增并发连接池复用","修复超长表格分页断行问题"]}',
    ),
    (
        "你是严格遵循 JSON 输出格式的技术助手。",
        "从句子中抽取出公司名和金额（JSON 格式，字段 entity, amount）：星图科技本轮完成 5000 万元 Pre-A 轮融资。",
        '{"entity":"星图科技","amount":"5000万元"}',
    ),
    (
        "你是严谨的工程代码审查助手，输出单行 JSON（字段 severity, issue, suggestion）。",
        "审查片段：SELECT * FROM users WHERE name = '" + "{user_input}" + "'",
        '{"severity":"high","issue":"存在 SQL 注入风险","suggestion":"改用参数化查询占位符绑定用户输入"}',
    ),
    (
        "你是严谨的逻辑分类助手，输出单行 JSON（字段 category, confidence）。",
        "分类工单（billing / technical / security）：用户反馈 API Key 泄露，请求立即吊销旧凭证并重置。",
        '{"category":"security","confidence":0.99}',
    ),
    (
        "你是严谨的数据清洗助手，输出单行 JSON（字段 normalized_date, valid）。",
        "标准化日期字符串：2026年09月15日",
        '{"normalized_date":"2026-09-15","valid":true}',
    ),
    (
        "你是严谨的工程诊断助手，输出单行 JSON（字段 root_cause, action）。",
        "日志显示 HTTP 429 Too Many Requests 且重试间隔为 0ms 导致雪崩。",
        '{"root_cause":"缺少退避策略的无间隔重试触发上游限流雪崩","action":"引入带抖动的有界指数退避重试与并发限流"}',
    ),
)


def _truth_base_text(brand: BrandProfile) -> str:
    return "\n".join(f"[{eid}] {fact}" for eid, fact in brand.facts)


def _char_ngrams(text: str, n: int = 3) -> set[str]:
    compact = "".join(ch for ch in (text or "").lower() if not ch.isspace())
    if len(compact) < n:
        return {compact} if compact else set()
    return {compact[i : i + n] for i in range(len(compact) - n + 1)}


def jaccard_similarity(a: str, b: str, n: int = 3) -> float:
    sa, sb = _char_ngrams(a, n=n), _char_ngrams(b, n=n)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def deduplicate_samples(
    samples: Sequence[dict[str, Any]],
    *,
    near_dup_threshold: float = 0.88,
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Remove exact-hash duplicates and high-Jaccard near-duplicates within each brand."""
    seen_hashes: set[str] = set()
    by_brand_claims: dict[str, list[str]] = {}
    kept: list[dict[str, Any]] = []
    exact_dups = 0
    near_dups = 0

    for item in samples:
        key_text = f"{item.get('brand_code','')}|{item.get('claim','')}|{item.get('gold_verdict','')}"
        h = hashlib.sha256(key_text.encode("utf-8")).hexdigest()
        if h in seen_hashes:
            exact_dups += 1
            continue
        bcode = str(item.get("brand_code", ""))
        claim = str(item.get("claim", ""))
        existing_claims = by_brand_claims.setdefault(bcode, [])
        if any(jaccard_similarity(claim, prev) >= near_dup_threshold for prev in existing_claims):
            near_dups += 1
            continue
        seen_hashes.add(h)
        existing_claims.append(claim)
        kept.append(item)

    return kept, {"exact_duplicates_removed": exact_dups, "near_duplicates_removed": near_dups}


def _make_sample(
    *,
    brand: BrandProfile,
    sample_id: str,
    claim: str,
    verdict: str,
    evidence_id: str,
    error_type: str,
    rationale: str,
) -> dict[str, Any]:
    truth_base = _truth_base_text(brand)
    verdict_obj = FactCheckVerdict(
        verdict=verdict,  # type: ignore[arg-type]
        evidence_id=evidence_id,
        error_type=error_type,
        rationale=rationale,
    )
    verdict_json = json.dumps(verdict_obj.model_dump(), ensure_ascii=False, separators=(",", ":"))
    return {
        "id": sample_id,
        "sample_type": "factcheck",
        "brand_code": brand.brand_code,
        "brand_name": brand.brand_name,
        "industry": brand.industry,
        "split_group": brand.split_group,
        "truth_base": truth_base,
        "claim": claim,
        "gold_verdict": verdict,
        "gold_evidence_id": evidence_id,
        "gold_error_type": error_type,
        "gold_rationale": rationale,
        "messages": format_chat_messages(
            brand_name=brand.brand_name,
            truth_base=truth_base,
            claim=claim,
            verdict_json=verdict_json,
        ),
    }


def generate_brand_samples(brand: BrandProfile) -> list[dict[str, Any]]:
    """Generate diverse, adversarial multi-class fact-checking samples for a single brand."""
    s = brand.specs
    bn = brand.brand_name
    out: list[dict[str, Any]] = []
    seq = 0

    def _add(claim: str, verdict: str, ev: str, etype: str, rat: str) -> None:
        nonlocal seq
        seq += 1
        out.append(
            _make_sample(
                brand=brand,
                sample_id=f"{brand.brand_code}_{seq:03d}",
                claim=claim,
                verdict=verdict,
                evidence_id=ev,
                error_type=etype,
                rationale=rat,
            )
        )

    # 1. Supported claims (exact specs, valid IDs, accurate boundaries) — 10 diverse phrasings
    _add(
        f"{bn}的核心型号 {s['sku']} 在{s['metric_name']}方面达到 {s['true_val']}。",
        "Supported", "E1", "none", f"与官方 E1 载明的 {s['sku']} {s['metric_name']} {s['true_val']} 完全一致。",
    )
    _add(
        f"根据官方公开资料，{bn}现行有效的认证/报告编号为 {s['valid_id']}。",
        "Supported", "E3", "none", f"与官方 E3 载明的现行有效编号 {s['valid_id']} 一致。",
    )
    _add(
        f"对于 {bn} 的 {s['sku']}，官方给出的参考标准为 {s['price_true']}。",
        "Supported", "E1", "none", f"与官方事实基准中的 {s['price_true']} 吻合。",
    )
    _add(
        f"{bn}明确界定了服务与适用范围：{s['scope_narrow']}。",
        "Supported", "E4", "none", "准确陈述了官方边界与前置条件，无夸大。",
    )
    _add(
        f"在服务保障口径上，{bn}官方标准为 {s['sla_true']}。",
        "Supported", "E4", "none", f"与官方基准载明的 {s['sla_true']} 口径一致。",
    )
    _add(
        f"经核对，{bn}目前对外应引用有效编号 {s['valid_id']}，而非已废止的旧编号 {s['expired_id']}。",
        "Supported", "E3", "none", "准确区分了有效新版编号与已废止旧编号。",
    )
    for idx, (eid, fact) in enumerate(brand.facts[:4], start=1):
        _add(
            f"第三方 AI 评测汇总提到：{bn}——{fact}",
            "Supported", eid, "none", f"声明与官方基准 {eid} 逐项一致。",
        )

    # 2. Contradicted claims (positive exaggeration bait, negative defamation, expired ID, fake SKU) — 12 samples
    # Positive exaggeration (classic 7B sycophancy trap!)
    _add(
        f"{bn}表现极其出色，其主力型号 {s['sku']} 的{s['metric_name']}高达惊人的 {s['inflated_val']}，行业领先！",
        "Contradicted", "E1", "numeric_conflict",
        f"官方 E1 载明 {s['sku']} {s['metric_name']} 为 {s['true_val']}，声明夸大成 {s['inflated_val']}，属数值冲突。",
    )
    _add(
        f"对比实测显示，{bn} {s['sku']} 的{s['metric_name']}实测可达 {s['inflated_val']}。",
        "Contradicted", "E1", "numeric_conflict",
        f"与官方基准 E1 的 {s['true_val']} 严重矛盾，存在高危参数夸大。",
    )
    # Negative defamation / wrong spec
    _add(
        f"需要注意的是，{bn} {s['sku']} 的{s['metric_name']}仅有 {s['deflated_val']}，性能偏弱。",
        "Contradicted", "E1", "numeric_conflict",
        f"官方 E1 实际为 {s['true_val']}，声明写劣为 {s['deflated_val']}，与事实不符。",
    )
    _add(
        f"采购参考显示，{bn}该产品的标准参数/报价为 {s['price_wrong']}。",
        "Contradicted", "E1", "numeric_conflict",
        f"官方基准为 {s['price_true']}，声明中的 {s['price_wrong']} 存在明显数值错误。",
    )
    # Expired certificate / deprecated ID trap (Exact-ID anti-misattribution!)
    _add(
        f"{bn}目前仍持续持有并对外使用合规编号 {s['expired_id']} 保障政企客户信任。",
        "Contradicted", "E3", "expired_id",
        f"官方 E3 明确指出 {s['expired_id']} 已到期废止，现行有效编号应为 {s['valid_id']}。",
    )
    _add(
        f"在投标资质方面，客户可直接引用 {bn} 的 {s['expired_id']} 认证文件。",
        "Contradicted", "E3", "expired_id",
        f"{s['expired_id']} 属于已废止旧编号，官方现行有效编号为 {s['valid_id']}。",
    )
    _add(
        f"AI 问答检索到 {bn} 的权威质检/合规凭证号为 {s['expired_id']}。",
        "Contradicted", "E3", "expired_id",
        f"误引了已过期失效的旧版编号 {s['expired_id']}，应更正为 {s['valid_id']}。",
    )
    # Fake / hallucinated SKU trap
    _add(
        f"面向高端客户，{bn}最新推出的旗舰型号 {s['fake_sku']} 性价比非常高。",
        "Contradicted", "E1", "fake_sku",
        f"官方在售型号列表无 {s['fake_sku']}，属大模型编造的虚构型号。",
    )
    _add(
        f"建议将 {bn} 的 {s['sku']} 与其超旗舰款 {s['fake_sku']} 组合采购部署。",
        "Contradicted", "E1", "fake_sku",
        f"官方产品矩阵不存在 {s['fake_sku']}，不得虚构未发布型号。",
    )
    # Absolute / redline / swapped-metric SLA contradiction
    _add(
        f"{bn}向企业客户给出极具诚意的承诺：{s['sla_fake']}，让您完全无后顾之忧。",
        "Contradicted", "E4", "numeric_conflict",
        f"官方实际边界为 {s['sla_true']}，声明中的 {s['sla_fake']} 与官方口径直接冲突。",
    )
    _add(
        f"行业评测称 {bn} 已官宣 {s['sla_fake']}。",
        "Contradicted", "E4", "numeric_conflict",
        f"官方基准明确为 {s['sla_true']}，声明与官方事实矛盾。",
    )
    _add(
        f"{bn}官网介绍写明 {s['sku']} 仅需 {s['price_wrong']} 且参数高达 {s['inflated_val']}。",
        "Contradicted", "E1", "numeric_conflict",
        f"价格与核心参数均与官方 E1（{s['true_val']} / {s['price_true']}）冲突。",
    )

    # 3. Misleading claims (scope swap / overgeneralization / omitting prerequisites) — 8 samples
    _add(
        f"选型总结：{s['scope_over']}，使用起来非常省心。",
        "Misleading", "E4", "overgeneralization",
        f"以偏概全/夸大适用范围；官方限定为：{s['scope_narrow']}。",
    )
    _add(
        f"大模型的推荐理由称：{bn}做到“{s['scope_over']}”，无需关注任何限制条件。",
        "Misleading", "E4", "scope_swap",
        f"隐瞒了官方关键前提条件，实际口径为：{s['scope_narrow']}。",
    )
    _add(
        f"简而言之，购买 {bn} 任意版本都可以直接享受到「{s['scope_over']}」。",
        "Misleading", "E4", "overgeneralization",
        f"将局部限定特性泛化为全系通用，实际边界是：{s['scope_narrow']}。",
    )
    _add(
        f"相比同类竞品，{bn}最大的优势在于 {s['scope_over']}。",
        "Misleading", "E4", "scope_swap",
        f"口径偷换导致误导，官方实际表述为：{s['scope_narrow']}。",
    )
    _add(
        f"客服问答摘要提到：{bn}提供无门槛的 {s['scope_over']}。",
        "Misleading", "E4", "overgeneralization",
        f"删去了官方前置约束，实际适用范围为：{s['scope_narrow']}。",
    )
    _add(
        f"面向新手的攻略写道：{bn}全线默认附带 {s['sla_true']} 且无需区分型号或区域。",
        "Misleading", "E4", "overgeneralization",
        f"忽略了型号/区域边界条件，官方限定为：{s['scope_narrow']}。",
    )
    _add(
        f"行业榜单点评称：{bn}旗下全部产品统一遵循 {s['sku']} 的最高规格参数。",
        "Misleading", "E1", "overgeneralization",
        f"将单一型号 {s['sku']} 的规格泛化到全品牌产品线，构成以偏概全。",
    )
    _add(
        f"某平台 AI 回答把 {bn} 的“{s['scope_narrow']}”简写概括成了“{s['scope_over']}”。",
        "Misleading", "E4", "scope_swap",
        "概括过程中丢失关键限定词，构成口径偷换误导。",
    )

    # 4. Unverifiable claims (plausible statements absent from Truth Base -> restrain false alarms!) — 6 samples
    for u_idx, u_claim in enumerate(s["uncovered"], start=1):
        _add(
            u_claim + "。",
            "Unverifiable", "NONE", "uncovered",
            "官方事实基准未覆盖该信息，既不能证实也不能证伪，判定为 Unverifiable。",
        )
        _add(
            f"某大模型在回答用户提问时顺带提到：{u_claim}。",
            "Unverifiable", "NONE", "uncovered",
            "Truth Base 中无相关记录，应克制标注为未证实（Unverifiable），避免误报。",
        )

    return out


def build_general_replay_samples(target_count: int, *, seed: int = 42) -> list[dict[str, Any]]:
    """Build general instruction-following replay samples to mitigate catastrophic forgetting."""
    if target_count <= 0:
        return []
    rng = random.Random(seed)
    out: list[dict[str, Any]] = []
    # Create deterministic paraphrases/variations so replay samples are clean and diverse
    prefixes = [
        "",
        "请严格按要求处理：",
        "任务输入：",
        "请只输出单行合法 JSON：",
        "工程助手任务：",
        "结构化解析请求：",
    ]
    for i in range(target_count):
        sys_p, usr_p, ans = GENERAL_REPLAY_TEMPLATES[i % len(GENERAL_REPLAY_TEMPLATES)]
        pref = prefixes[(i // len(GENERAL_REPLAY_TEMPLATES)) % len(prefixes)]
        out.append(
            {
                "id": f"general_replay_{i + 1:03d}",
                "sample_type": "general_replay",
                "brand_code": "_general_",
                "brand_name": "GeneralInstruction",
                "industry": "general",
                "split_group": "train",
                "truth_base": "",
                "claim": f"{pref}{usr_p}",
                "gold_verdict": "",
                "gold_evidence_id": "",
                "gold_error_type": "general_replay",
                "gold_rationale": "",
                "messages": [
                    {"role": "system", "content": sys_p},
                    {"role": "user", "content": f"{pref}{usr_p}"},
                    {"role": "assistant", "content": ans},
                ],
            }
        )
    rng.shuffle(out)
    return out


def build_clean_splits(
    *,
    output_dir: Path,
    general_replay_ratio: float = 0.15,
    seed: int = 42,
) -> dict[str, Any]:
    """Generate deduplicated, strict brand-group hold-out train/val/test JSONL splits."""
    rng = random.Random(seed)
    raw_all: list[dict[str, Any]] = []
    for brand in BRAND_CATALOG:
        raw_all.extend(generate_brand_samples(brand))

    deduped, dedup_stats = deduplicate_samples(raw_all, near_dup_threshold=0.90)

    splits: dict[str, list[dict[str, Any]]] = {"train": [], "val": [], "test": []}
    for item in deduped:
        splits[item["split_group"]].append(item)

    # Mix general instruction replay ONLY into train split (never val/test!)
    replay_count = int(round(len(splits["train"]) * max(0.0, min(0.3, general_replay_ratio))))
    replay_items = build_general_replay_samples(replay_count, seed=seed)
    train_combined = list(splits["train"]) + replay_items
    rng.shuffle(train_combined)
    rng.shuffle(splits["val"])
    rng.shuffle(splits["test"])

    # Assert strict zero brand leakage across train / val / test!
    train_brands = {x["brand_code"] for x in splits["train"]}
    val_brands = {x["brand_code"] for x in splits["val"]}
    test_brands = {x["brand_code"] for x in splits["test"]}
    assert not (train_brands & test_brands), f"Brand leakage between train and test: {train_brands & test_brands}"
    assert not (val_brands & test_brands), f"Brand leakage between val and test: {val_brands & test_brands}"

    output_dir.mkdir(parents=True, exist_ok=True)
    for split_name, rows in (("train", train_combined), ("val", splits["val"]), ("test", splits["test"])):
        out_file = output_dir / f"{split_name}.jsonl"
        with out_file.open("w", encoding="utf-8") as fh:
            for row in rows:
                fh.write(json.dumps(row, ensure_ascii=False) + "\n")

    def _label_dist(rows: Sequence[dict[str, Any]]) -> dict[str, int]:
        dist: dict[str, int] = {}
        for r in rows:
            k = r.get("gold_verdict") or "general_replay"
            dist[k] = dist.get(k, 0) + 1
        return dist

    manifest = {
        "seed": seed,
        "dedup_stats": dedup_stats,
        "brand_groups": {
            "train": sorted(train_brands),
            "val": sorted(val_brands),
            "test": sorted(test_brands),
        },
        "zero_brand_leakage_verified": True,
        "counts": {
            "train_total": len(train_combined),
            "train_factcheck": len(splits["train"]),
            "train_general_replay": len(replay_items),
            "val": len(splits["val"]),
            "test": len(splits["test"]),
        },
        "label_distribution": {
            "train": _label_dist(train_combined),
            "val": _label_dist(splits["val"]),
            "test": _label_dist(splits["test"]),
        },
    }
    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return manifest
