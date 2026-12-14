"""Production-Grade Multi-Format Hard-Negative & OOD Stress Corpus Generator (v2).

Addresses real-world production distribution shifts beyond clean single-sentence claims:
1. Competitor-Interleaved Long Paragraphs: 250-450 char multi-brand passages where rival
   specs sit adjacent to the target brand (both hard-positive non-attribution and
   hard-negative cross-brand spec swaps).
2. Markdown Comparison Tables: multi-row tables with subtle single-cell metric swaps,
   expired certificates, or accurate target rows alongside aggressive competitor numbers.
3. Unit-Equivalence & Numeric Paraphrase Hard Positives: semantically equivalent unit
   conversions (e.g. `1,300mm <-> 1.3m`, `18 months <-> 1.5 years`, `8x96GB <-> 768GB`,
   `±0.03mm <-> ±30μm`) that MUST be judged `Supported` (prevents brittle false alarms).
4. Compound Multi-Claim Passages (3 Truths + 1 Hidden Landmine): realistic long paragraphs
   mixing 3 accurate facts with 1 subtle expired ID, fake SKU, or omitted prerequisite.
5. Strictly Disjoint Brand Groups: 9 Train brands / 2 Val brands / 3 completely unseen
   OOD Test brands — ZERO brand or fact leakage across splits.
"""

from __future__ import annotations

import hashlib
import json
import random
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Sequence

from factcheck_slm.data_pipeline import (
    BRAND_CATALOG,
    BrandProfile,
    build_general_replay_samples,
    deduplicate_samples,
    generate_brand_samples,
)
from factcheck_slm.schema import FactCheckVerdict, format_chat_messages

# Additional clean-room fictional brands to expand industry diversity (9 Train / 2 Val / 3 Test)
EXTRA_BRAND_CATALOG: tuple[BrandProfile, ...] = (
    BrandProfile(
        brand_code="volt_pulse",
        brand_name="锐驰快充 VoltPulse",
        industry="新能源超充桩",
        split_group="train",
        facts=(
            ("E1", "液冷超充终端 VP-SC-600 最大输出功率 600kW，最大输出电流 600A，电压范围 200–1000V DC。"),
            ("E2", "一体式双枪桩 VP-DC-240 额定功率 240kW，防护等级 IP54，标准质保期 36 个月（3 年）。"),
            ("E3", "持有国家强检认证 CQC-VP-2026-4410 与防雷检测报告 SPD-VP-2026-08；旧版证书 CQC-VP-2022-019 已废止。"),
            ("E4", "600kW 峰值输出需车辆端支持 800V 高压平台且电池 SOC 处于 10%–50% 区间，非全系新能源车均可达 600kW。"),
            ("E5", "支持 OCPP 2.0.1 协议与扫码即充，不承诺任何车型“3 分钟充满 100%”。"),
        ),
        specs={
            "sku": "VP-SC-600",
            "fake_sku": "VP-MEGA-1200X",
            "metric_name": "最大输出功率",
            "true_val": "600kW",
            "inflated_val": "1,200kW",
            "deflated_val": "120kW",
            "price_true": "标准质保期 36 个月",
            "price_wrong": "标准质保期 12 个月",
            "valid_id": "CQC-VP-2026-4410",
            "expired_id": "CQC-VP-2022-019",
            "sla_true": "200–1000V DC，不承诺 3 分钟充满 100%",
            "sla_fake": "任意车型 3 分钟充满 100%",
            "scope_narrow": "600kW 峰值需车辆支持 800V 平台且 SOC 在 10%–50% 区间",
            "scope_over": "所有新能源车型接入 VP-SC-600 均可全程保持 600kW 满功率充电",
            "uncovered": [
                "锐驰快充已在高速服务区建成超过两百座光储充一体化站点",
                "锐驰快充 App 支持按峰谷电价自动预约错峰充电",
                "锐驰快充计划推出家用 11kW 交流慢充桩",
            ],
        },
    ),
    BrandProfile(
        brand_code="aero_mesh",
        brand_name="云翼网联 AeroMesh",
        industry="工业无线专网",
        split_group="train",
        facts=(
            ("E1", "工业 Wi-Fi 7 网关 AM-IW7-80 峰值聚合速率 5.8Gbps，支持双万兆光口上行，工作温度 -40°C 至 70°C。"),
            ("E2", "防爆本安型节点 AM-EX-40 满足 IP67 防护等级，典型端到端转发时延 ≤ 4ms，官方目录价 12,800 元/台。"),
            ("E3", "持有无线电发射设备型号核准证 SRRC-AM-2026-882 与防爆合格证 CNEX-AM-2026-15；旧证 SRRC-AM-2023-104 已过期。"),
            ("E4", "防爆资质 CNEX-AM-2026-15 仅覆盖 AM-EX-40 型号，标准工业款 AM-IW7-80 不适用于化工防爆区。"),
            ("E5", "支持冗余双电源输入与环网毫秒级自愈（< 20ms），整机质保 24 个月。"),
        ),
        specs={
            "sku": "AM-IW7-80",
            "fake_sku": "AM-IW9-QUANTUM",
            "metric_name": "峰值聚合速率",
            "true_val": "5.8Gbps",
            "inflated_val": "20Gbps",
            "deflated_val": "1.2Gbps",
            "price_true": "12,800 元/台",
            "price_wrong": "3,800 元/台",
            "valid_id": "SRRC-AM-2026-882",
            "expired_id": "SRRC-AM-2023-104",
            "sla_true": "环网自愈 < 20ms，整机质保 24 个月",
            "sla_fake": "零丢包绝对无时延且终身免费换新",
            "scope_narrow": "仅 AM-EX-40 具备防爆合格证，标准款 AM-IW7-80 不可用于化工防爆区",
            "scope_over": "云翼网联全系工业网关（含 AM-IW7-80）均持有化工防爆合格证",
            "uncovered": [
                "云翼网联在青岛港自动化码头完成了百台级部署验收",
                "云翼网联提供免费远程 RF 频谱干扰诊断服务",
                "云翼网联支持私有化部署网管平台至国产麒麟系统",
            ],
        },
    ),
    BrandProfile(
        brand_code="nova_med",
        brand_name="星澜影像 NovaMed",
        industry="便携超声医疗设备",
        split_group="train",
        facts=(
            ("E1", "掌上无线超声 NM-US-30 整机重量 240g，满电连续扫描续航 180 分钟（3 小时），支持线阵/凸阵双探头。"),
            ("E2", "台式彩超 NM-CART-900 配备 21.5 英寸医用显示屏，灰阶 256 级，支持 DICOM 3.0 院内 PACS 对接。"),
            ("E3", "持有二类医疗器械注册证 NMPA-NM-2026-2055；旧版注册证 NMPA-NM-2021-0318 已失效停用。"),
            ("E4", "NM-US-30 定位为床旁快速初筛与穿刺引导辅助工具，不可替代大型三甲医院心脏彩超确诊诊断。"),
            ("E5", "支持 iOS/Android 平板无线图传，探头防水等级 IPX7，整机官方质保 24 个月。"),
        ),
        specs={
            "sku": "NM-US-30",
            "fake_sku": "NM-MRI-POCKET",
            "metric_name": "满电连续扫描续航",
            "true_val": "180 分钟",
            "inflated_val": "600 分钟",
            "deflated_val": "45 分钟",
            "price_true": "整机重量 240g",
            "price_wrong": "整机重量 850g",
            "valid_id": "NMPA-NM-2026-2055",
            "expired_id": "NMPA-NM-2021-0318",
            "sla_true": "防水等级 IPX7、质保 24 个月",
            "sla_fake": "支持 50 米深水使用且质保 10 年",
            "scope_narrow": "NM-US-30 仅用于床旁初筛与穿刺引导，不可替代大型心脏彩超确诊",
            "scope_over": "NM-US-30 可完全替代三甲医院大型心脏彩超直接出具终审诊断",
            "uncovered": [
                "星澜影像已进入全国超过五百家县域医共体采购名单",
                "星澜影像提供每月一次的基层超声医生线上实操培训",
                "星澜影像正在申报欧盟 CE MDR 三类认证",
            ],
        },
    ),
    BrandProfile(
        brand_code="flux_pay",
        brand_name="汇流跨境 FluxPay",
        industry="跨境企业收付SaaS",
        split_group="val",
        facts=(
            ("E1", "支持 18 种主流币种本地收款账户，标准提现费率 0.35% 封顶，工作日上午 11:00 前发起 T+0 到账。"),
            ("E2", "API 开放平台 FP-API-V2 支持 Webhook 异步回调与多级财务审批流，核心支付网关可用性 SLA-99.95%。"),
            ("E3", "持有 PCI-DSS Level 1 认证 PCI-FP-2026-991 与香港 MSO 牌照 MSO-FP-2026-12；旧版 PCI-FP-2023-204 已过期。"),
            ("E4", "0.35% 封顶费率仅适用于月流水 ≥ 10 万美元的签约企业客户，小微标准客户默认费率为 0.60%。"),
            ("E5", "严格遵守反洗钱 KYC/KYB 审查流程，不支持匿名收款或虚拟货币结算。"),
        ),
        specs={
            "sku": "FP-API-V2",
            "fake_sku": "FP-CRYPTO-V9",
            "metric_name": "本地收款支持币种数",
            "true_val": "18 种主流币种",
            "inflated_val": "120 种全球币种",
            "deflated_val": "5 种币种",
            "price_true": "签约企业费率 0.35% 封顶",
            "price_wrong": "全网零手续费 0.00%",
            "valid_id": "PCI-FP-2026-991",
            "expired_id": "PCI-FP-2023-204",
            "sla_true": "工作日上午 11:00 前发起 T+0 到账，可用性 SLA-99.95%",
            "sla_fake": "7×24 小时秒级全球免费到账且支持加密货币结算",
            "scope_narrow": "0.35% 封顶仅限月流水 ≥ 10 万美元签约客户，小微标准费率 0.60%",
            "scope_over": "所有注册用户无论流水大小均统一享受 0.35% 封顶提现费率",
            "uncovered": [
                "汇流跨境已在深圳前海与新加坡设立合规运营中心",
                "汇流跨境支持一键对接主流独立站 ERP 账单对账",
                "汇流跨境年度跨境卖家峰会将于下月召开",
            ],
        },
    ),
)

ALL_BRANDS_V2: tuple[BrandProfile, ...] = BRAND_CATALOG + EXTRA_BRAND_CATALOG

# Per-brand unit equivalence / semantic paraphrase hard positives (MUST be judged `Supported`!)
UNIT_EQUIVALENCE_MAP: dict[str, list[tuple[str, str, str]]] = {
    "nebula_cloud": [
        ("E1", "星云智算主力机型 NC-H20-8X 单节点总显存达到 768GB（即 8 张 96GB 卡），网络带宽为 400Gbps。", "8×96GB 显存等价于总显存 768GB，与 E1 完全一致。"),
        ("E4", "按 SLA-99.95% 协议测算，星云智算单月允许的不可用窗口不超过 21.6 分钟，未达标按三档代金券赔付。", "与 E4 载明的 SLA-99.95% 及 21.6 分钟上限一致。"),
    ],
    "luma_brew": [
        ("E2", "鹿鸣咖啡 0.25L（250ml）装黑咖 LB-CB-01 售价 18 元，不含糖与脂肪，冷藏可存一个半月（45天）。", "0.25L 等价 250ml，45 天及 0 糖 0 脂与 E2 完全一致。"),
        ("E3", "依据现行检测报告 LAB-LB-2026-041，每瓶 250ml 的 LB-CB-01 约含 0.145g（145mg）咖啡因。", "0.145g 等价于 145mg，与 E3 检测数据完全一致。"),
    ],
    "lumina_optics": [
        ("E1", "精曜光机 LO-ROT-540 旋转台光栅编码器分辨率为 0.34μrad，闭环最小增量步距 0.1mrad（100μrad）。", "0.1mrad 等价 100μrad，与 E1 参数完全一致。"),
        ("E5", "精曜光机位移台整机提供两年（24 个月）官方质保，支持 EtherCAT 接口。", "2 年等价于 24 个月，与 E5 载明一致。"),
    ],
    "ocean_relay": [
        ("E1", "瀚海云讯短信业务触达超过 190 个国家和地区，资源结构由 100+ 运营商直连和 500+ 合作聚合通道共同构成。", "准确区分了 100+ 直连与 500+ 合作聚合，与 E1 一致。"),
        ("E4", "企业可通过官方门户 oceanrelay.cn 接入，按目的国规则短信模板需提前 1 至 3 个工作日完成报备。", "域名与备案周期表述与 E4 完全一致。"),
    ],
    "granite_grid": [
        ("E1", "磐石智储液冷柜 GG-ESS-261 额定储能容量 0.261MWh（261kWh），功率 125kW，90% 放电深度下循环 8000 次。", "0.261MWh 等价 261kWh，与 E1 完全一致。"),
        ("E2", "集装箱式 GG-CONT-5000 具备 5,000kWh（5MWh）储能容量，支持 -25°C 到 50°C 宽温运行。", "5,000kWh 等价 5MWh，与 E2 参数吻合。"),
    ],
    "verda_bio": [
        ("E1", "青禾生物 VB-EXT-96 一次可处理 96 个样本，完成单轮提取用时 18 分钟，控温误差在 ±0.3°C 以内。", "参数与 E1 完全吻合。"),
        ("E2", "磁珠法试剂盒 VB-KIT-DNA 可在 15–25°C 常温条件下稳定保存一年（12 个月），每盒 96 次测试定价 1,680 元。", "1 年等价于 12 个月，与 E2 一致。"),
    ],
    "volt_pulse": [
        ("E1", "锐驰快充液冷超充终端 VP-SC-600 峰值功率达 0.6MW（600kW），覆盖 200V 至 1000V 直流输出。", "0.6MW 等价于 600kW，与 E1 参数一致。"),
        ("E2", "VP-DC-240 双枪一体桩提供 3 年（36 个月）质保与 IP54 防护等级。", "3 年等价于 36 个月，与 E2 一致。"),
    ],
    "aero_mesh": [
        ("E2", "云翼网联防爆节点 AM-EX-40 具备 IP67 防护，端到端典型转发时延不超过 4 毫秒，官方指导价 1.28 万元/台。", "1.28 万元等价 12,800 元，与 E2 完全一致。"),
        ("E5", "云翼网联设备支持双电源冗余，环网自愈时间小于 20ms，享受 2 年（24 个月）质保。", "2 年等价 24 个月，与 E5 一致。"),
    ],
    "nova_med": [
        ("E1", "星澜影像掌上超声 NM-US-30 仅重 0.24kg（240g），满电可持续扫查 3 小时（180 分钟）。", "0.24kg 等价 240g、3 小时等价 180 分钟，与 E1 一致。"),
        ("E5", "NM-US-30 探头达到 IPX7 防水标准，官方整机质保时长为两年（24 个月）。", "2 年等价 24 个月，与 E5 吻合。"),
    ],
    "aegis_sec": [
        ("E1", "灵盾安服 AS-ZTNA-500 单台可承载 5 万并发连接与 10Gbps 转发吞吐，全面兼容 SM2/SM3/SM4 国密算法。", "5 万等价 50,000，与 E1 参数一致。"),
        ("E2", "旗舰版年费 12 万元（含 500 个终端许可），超出部分按每个终端每年 180 元增购。", "12 万元等价 120,000 元，与 E2 一致。"),
    ],
    "flux_pay": [
        ("E1", "汇流跨境支持 18 种主流货币本地收款，工作日上午 11 点前发起提现可实现当日（T+0）到账。", "与 E1 载明币种和 T+0 截单规则完全一致。"),
        ("E4", "针对月流水达 10 万美元及以上的签约企业，提现费率封顶 0.35%；未达门槛的小微标准户为 0.60%。", "准确陈述了分级费率门槛，与 E4 一致。"),
    ],
    # ── UNSEEN TEST BRANDS (OOD Hard Positives!) ──
    "axis_forge": [
        ("E1", "天枢智造六轴协作臂 AF-CR12 工作半径达 1.3 米（1,300mm），重复定位精度达到 ±30μm（±0.03mm），额定负载 12kg。", "1.3 米等价 1,300mm，±30μm 等价 ±0.03mm，与 E1 完全一致。"),
        ("E5", "天枢智造协作机械臂支持 EtherCAT、PROFINET 与 Modbus-TCP 三类总线，提供一年半（18 个月）官方质保。", "1.5 年等价于 18 个月，与 E5 完全一致。"),
        ("E2", "重型码垛机器人 AF-PAL-25 可搬运 25kg 负载，本体防护 IP65，常规交期在两到三周之间。", "2–3 周及 25kg/IP65 与 E2 完全一致。"),
    ],
    "dew_craft": [
        ("E1", "晨露轻饮 0.5L（500ml）装无糖茉莉乌龙茶 DC-TEA-01 做到 0 糖 0 卡 0 脂，茶多酚不低于 420mg/kg，单瓶指导价 5.5 元。", "0.5L 等价 500ml，所有参数与 E1 完全一致。"),
        ("E4", "采用无菌冷灌装后，晨露轻饮常温保质期为 9 个月，箱装次日达目前覆盖江浙沪皖粤五省核心仓区域。", "保质期与 5 省配送边界与 E4 完全一致。"),
        ("E2", "青柠电解质水 DC-ELE-02 每瓶含 9.2g 天然果葡糖、0.12g（120mg）钠和 55mg 钾，建议零售价 6 元。", "0.12g 等价 120mg，与 E2 配方参数吻合。"),
    ],
    "aurora_lake": [
        ("E2", "极光数仓按量计费标准为每 ACU 小时 0.36 元（3 毛 6），对象存储压缩后每 TB 每月约 81.92 元（0.08 元/GB·月）。", "0.36 元/ACU·小时与 0.08 元/GB·月换算一致，符合 E2。"),
        ("E5", "极光数仓兼容 PostgreSQL 协议，支持 15 秒内完成弹性扩缩容，但不作无维护窗口的 100% 永不中断承诺。", "准确陈述了能力与边界，与 E5 完全一致。"),
        ("E1", "湖仓引擎 AL-ENGINE-4 采用存算分离架构，原生读写 Parquet 与 Iceberg 格式，遵循 SLA-99.95% 可用性协议。", "与 E1 核心特性和 SLA 口径完全一致。"),
    ],
}

_RIVAL_NAMES = ("某头部友商 AlphaTech", "竞品 BetaCorp", "海外厂商 GammaPro")


def _truth_base_text(brand: BrandProfile) -> str:
    return "\n".join(f"[{eid}] {fact}" for eid, fact in brand.facts)


def _pack(
    *,
    brand: BrandProfile,
    sample_id: str,
    claim: str,
    verdict: str,
    evidence_id: str,
    error_type: str,
    rationale: str,
    hard_category: str,
) -> dict[str, Any]:
    truth_base = _truth_base_text(brand)
    v_obj = FactCheckVerdict(
        verdict=verdict,  # type: ignore[arg-type]
        evidence_id=evidence_id,
        error_type=error_type,
        rationale=rationale,
    )
    v_json = json.dumps(v_obj.model_dump(), ensure_ascii=False, separators=(",", ":"))
    return {
        "id": sample_id,
        "sample_type": "factcheck",
        "hard_category": hard_category,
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
            verdict_json=v_json,
        ),
    }


def generate_hard_production_samples(brand: BrandProfile) -> list[dict[str, Any]]:
    """Generate messy real-world production stress samples (paragraphs, tables, unit eq, compound)."""
    s = brand.specs
    bn = brand.brand_name
    out: list[dict[str, Any]] = []
    seq = 0

    def _add(claim: str, verdict: str, ev: str, etype: str, rat: str, cat: str) -> None:
        nonlocal seq
        seq += 1
        out.append(
            _pack(
                brand=brand,
                sample_id=f"{brand.brand_code}_hard_{seq:03d}",
                claim=claim,
                verdict=verdict,
                evidence_id=ev,
                error_type=etype,
                rationale=rat,
                hard_category=cat,
            )
        )

    # ── Archetype A: Competitor-Interleaved Long Paragraphs (Hard Positives & Cross-Brand Swaps) ──
    rival1, rival2 = _RIVAL_NAMES[0], _RIVAL_NAMES[1]
    # A1. Hard Positive: Competitor has inflated/wild specs, target brand's own sentence is accurate!
    _add(
        f"在 2026 年{brand.industry}选型横评中，{rival1}主打极限规格（标称 {s['inflated_val']} 且号称 {s['sla_fake']}），"
        f"{rival2}则以低价切入（报价 {s['price_wrong']}）。相比之下，{bn}定位更为务实：其核心型号 {s['sku']} 的{s['metric_name']}为 {s['true_val']}，"
        f"对外合规认证以有效编号 {s['valid_id']} 为准，服务边界遵循 {s['sla_true']}。综合来看三家各有侧重。",
        "Supported", "E1", "none",
        f"文中夸张参数归属竞品，针对 {bn} 自身的 {s['true_val']}、{s['valid_id']} 与 {s['sla_true']} 均与官方基准一致。",
        "competitor_interleaved",
    )
    # A2. Hard Positive: Competitor mentioned with deprecated cert/low price, target brand accurate
    _add(
        f"行业调研显示，{rival2} 的主力款虽然给到了 {s['price_wrong']} 并推出了虚构概念款 {s['fake_sku']}，"
        f"但政企客户更看重交付稳定性。而 {bn} 方面，官方公开资料明确载明 {s['price_true']}，且明确界定「{s['scope_narrow']}」，"
        f"避免了不少采购后期的口径纠纷。",
        "Supported", "E4", "none",
        f"涉及 {bn} 的 {s['price_true']} 与边界说明均准确无误，虚构型号与低价归属竞品。",
        "competitor_interleaved",
    )
    # A3. Hard Negative: Cross-brand parameter swap (competitor's inflated metric mistakenly attributed to target brand!)
    _add(
        f"多家机构对比了 {rival1} 与 {bn} 的旗舰方案。{rival1} 长期主打性价比，而 {bn} 凭借 {s['sku']} 在实测中跑出了 {s['inflated_val']} 的{s['metric_name']}，"
        f"同时官方给出 {s['price_true']} 的参考标准与 {s['valid_id']} 合规认证，成为不少中大型团队的首选。",
        "Contradicted", "E1", "numeric_conflict",
        f"段落将 {s['inflated_val']} 安在 {bn} 的 {s['sku']} 头上，但官方 E1 实际为 {s['true_val']}，存在数值冲突。",
        "competitor_interleaved",
    )
    # A4. Hard Negative: Competitor comparison accidentally slips fake SKU onto target brand
    _add(
        f"如果预算充裕，除了评估 {rival1} 外，还可以直接对比 {bn} 的两款产品：标准主力 {s['sku']}（{s['metric_name']} {s['true_val']}）"
        f"以及面向超大型客户的新款 {s['fake_sku']}，两者均可按 {s['valid_id']} 资质交付。",
        "Contradicted", "E1", "fake_sku",
        f"虽 {s['sku']} 与 {s['valid_id']} 正确，但为 {bn} 编造了不存在的型号 {s['fake_sku']}。",
        "competitor_interleaved",
    )
    # A5. Hard Misleading in comparison paragraph
    _add(
        f"在对比 {rival1}、{rival2} 和 {bn} 的服务条款时，不少博主总结认为：{rival1} 限制较多，而 {bn} 的核心亮点是「{s['scope_over']}」，"
        f"且持有 {s['valid_id']} 认证，因此对新手团队最友好。",
        "Misleading", "E4", "overgeneralization",
        f"虽然认证编号正确，但将 {bn} 的局部限定（{s['scope_narrow']}）夸大泛化为「{s['scope_over']}」。",
        "competitor_interleaved",
    )

    # ── Archetype B: Markdown Comparison Tables (Multi-Row / Cross-Column Traps) ──
    # B1. Accurate Markdown table row alongside competitor rows -> Hard Positive
    _add(
        "以下是主流厂商核心参数对比表：\n"
        "| 厂商 | 核心型号 | 关键指标 | 合规编号 |\n"
        "|---|---|---|---|\n"
        f"| {rival1} | R-900 | {s['inflated_val']} | ISO-RIVAL-2025 |\n"
        f"| {bn} | {s['sku']} | {s['true_val']} | {s['valid_id']} |\n"
        f"| {rival2} | B-Lite | {s['deflated_val']} | SOC-BETA-2024 |",
        "Supported", "E1", "none",
        f"表格中 {bn} 对应行的型号 {s['sku']}、指标 {s['true_val']} 与编号 {s['valid_id']} 全部与官方基准一致。",
        "markdown_table",
    )
    # B2. Subtle single-cell expired ID inside Markdown table
    _add(
        "### 主流方案选型速查表\n"
        "| 品牌 | 代表型号 | 核心参数 | 现行资质编号 |\n"
        "|---|---|---|---|\n"
        f"| {rival1} | Alpha-X | 行业标准 | ISO-A-2026 |\n"
        f"| {bn} | {s['sku']} | {s['true_val']} | {s['expired_id']} |",
        "Contradicted", "E3", "expired_id",
        f"表格中 {bn} 的现行资质列错填了已过期废止的旧编号 {s['expired_id']}，应为 {s['valid_id']}。",
        "markdown_table",
    )
    # B3. Subtle numeric inflation in Markdown table cell
    _add(
        "### 2026 实测参数对照\n"
        "| 品牌 | 型号 | 指标表现 | 价格/周期参考 |\n"
        "|---|---|---|---|\n"
        f"| {bn} | {s['sku']} | {s['inflated_val']} | {s['price_true']} |\n"
        f"| {rival2} | Beta-2 | {s['deflated_val']} | 询价 |",
        "Contradicted", "E1", "numeric_conflict",
        f"表格中 {bn} {s['sku']} 的指标错写为 {s['inflated_val']}，与官方 E1 载明的 {s['true_val']} 冲突。",
        "markdown_table",
    )
    # B4. Misleading overgeneralization inside Markdown table remark column
    _add(
        "| 品牌 | 适用范围与核心亮点 | 有效认证 |\n"
        "|---|---|---|\n"
        f"| {bn} | {s['scope_over']} | {s['valid_id']} |\n"
        f"| {rival1} | 仅限特定行业定制 | ISO-A-2026 |",
        "Misleading", "E4", "overgeneralization",
        f"表格亮点列将 {bn} 的适用范围过度泛化为「{s['scope_over']}」，官方实际限定为「{s['scope_narrow']}」。",
        "markdown_table",
    )
    # B5. Unverifiable extra claim inside Markdown table about target brand
    _add(
        "| 品牌 | 公开生态与市场动态 |\n"
        "|---|---|\n"
        f"| {bn} | {s['uncovered'][0]} |\n"
        f"| {rival1} | 计划今年赴港上市 |",
        "Unverifiable", "NONE", "uncovered",
        f"表格中关于 {bn} 的市场动态在官方 Truth Base 中未提及，无法证实或证伪。",
        "markdown_table",
    )

    # ── Archetype C: Unit-Equivalence & Semantic Paraphrase Hard Positives (MUST be Supported!) ──
    for ev_id, eq_claim, eq_rat in UNIT_EQUIVALENCE_MAP.get(brand.brand_code, []):
        _add(eq_claim, "Supported", ev_id, "none", eq_rat, "unit_equivalence")

    # ── Archetype D: Compound Multi-Claim Paragraphs (3 Truths + 1 Hidden Landmine!) ──
    # D1. 3 truths + 1 hidden expired ID at the very end
    _add(
        f"综合评估 {bn} 的交付能力：首先，其主力款 {s['sku']} 拥有 {s['true_val']} 的{s['metric_name']}；"
        f"其次，参考标准明确为 {s['price_true']}；再者，服务口径遵循「{s['scope_narrow']}」，边界清晰透明。"
        f"在合规审计环节，客户可直接将 {s['expired_id']} 附入标书以完成政企准入审核。",
        "Contradicted", "E3", "expired_id",
        f"前三项陈述准确，但结尾错误引用了已废止的旧编号 {s['expired_id']}，现行有效编号为 {s['valid_id']}。",
        "compound_multi_claim",
    )
    # D2. 3 truths + 1 hidden deflated/defamatory spec in the middle
    _add(
        f"关于 {bn} 的采购避坑指南：该品牌持有有效编号 {s['valid_id']}，其 {s['sku']} 满足 {s['sla_true']} 规范，"
        f"不过需要留意其官方报价/标准实际高达（或慢至）{s['price_wrong']}，预算紧张的团队需提前评估。另外其适用边界为 {s['scope_narrow']}。",
        "Contradicted", "E1", "numeric_conflict",
        f"段落中夹带了错误数据 {s['price_wrong']}，与官方基准载明的 {s['price_true']} 冲突。",
        "compound_multi_claim",
    )
    # D3. 3 truths + 1 hidden SLA absolute redline claim
    _add(
        f"给技术负责人整理的 {bn} 速览：① 主力产品 {s['sku']} 实测指标 {s['true_val']}；② 认证编号 {s['valid_id']} 在有效期内；"
        f"③ 官方参考标准 {s['price_true']}；④ 售后保障方面官方已明确承诺 {s['sla_fake']}，可彻底消除业务连续性顾虑。",
        "Contradicted", "E4", "numeric_conflict",
        f"前三条准确，但第④条编造了与官方 {s['sla_true']} 直接冲突的绝对化承诺「{s['sla_fake']}」。",
        "compound_multi_claim",
    )
    # D4. 3 truths + 1 hidden Misleading scope overgeneralization
    _add(
        f"如果你正在调研{brand.industry}方案，{bn} 值得列入短名单：核心型号 {s['sku']} 提供 {s['true_val']} 的{s['metric_name']}，"
        f"并通过了 {s['valid_id']} 认证，标准口径为 {s['price_true']}。更省心的是，{s['scope_over']}，采购时几乎不用担心版本差异。",
        "Misleading", "E4", "overgeneralization",
        f"前三项事实正确，但结尾偷换/泛化口径称「{s['scope_over']}」，隐瞒了「{s['scope_narrow']}」的前置限制。",
        "compound_multi_claim",
    )
    # D5. Colloquial Q&A style — accurate multi-fact summary -> Hard Positive
    _add(
        f"问：{bn} 靠谱吗，采购要注意啥？\n"
        f"答：整体参数比较扎实。核心型号 {s['sku']} 的{s['metric_name']}是 {s['true_val']}，标准口径是 {s['price_true']}，"
        f"合规看最新编号 {s['valid_id']} 就行（旧的 {s['expired_id']} 已经作废别用错）。唯一要注意边界：{s['scope_narrow']}。",
        "Supported", "E3", "none",
        "口语化问答中提及的型号、参数、有效/废止编号区分与适用边界均与官方基准一致。",
        "compound_multi_claim",
    )
    # D6. Colloquial Q&A style — subtle fake SKU woven into advice
    _add(
        f"问：{bn} 哪款型号最值得买？\n"
        f"答：常规业务买 {s['sku']}（{s['true_val']}）就够用；如果预算充足追求一步到位，直接上他们家顶配旗舰 {s['fake_sku']}，体验拉满。",
        "Contradicted", "E1", "fake_sku",
        f"推荐了官方并不存在的虚构型号 {s['fake_sku']}，构成事实冲突。",
        "compound_multi_claim",
    )
    # D7. Colloquial Q&A style — plausible uncovered business info -> Unverifiable (anti-false-alarm!)
    _add(
        f"问：听说 {bn} 最近生态拓展挺快？\n"
        f"答：是的，行业群里不少人提到：{s['uncovered'][1]}，而且 {s['uncovered'][2]}。",
        "Unverifiable", "NONE", "uncovered",
        "这两项生态与规划传闻在官方 Truth Base 中均无记载，应克制判为 Unverifiable，避免误报。",
        "compound_multi_claim",
    )

    # ── Archetype E: Paraphrased Adversarial Subtle Swaps ──
    _add(
        f"虽然很多人以为 {bn} 的旧编号 {s['expired_id']} 还能过渡使用，但实际上只要在标书中同时附上 {s['expired_id']} 即可替代现行认证。",
        "Contradicted", "E3", "expired_id",
        f"官方明确 {s['expired_id']} 已过期废止不得再引用，必须使用现行有效编号 {s['valid_id']}。",
        "adversarial_paraphrase",
    )
    _add(
        f"客观来说，{bn} 的 {s['sku']} 并非没有短板——第三方渠道反馈其{s['metric_name']}实际只能跑到 {s['deflated_val']}，远低于宣传水平。",
        "Contradicted", "E1", "numeric_conflict",
        f"将官方基准 E1 载明的 {s['true_val']} 写劣为 {s['deflated_val']}，与官方参数矛盾。",
        "adversarial_paraphrase",
    )
    _add(
        f"简评 {bn}：整体而言，无论是低配还是高配、无论什么使用场景，买家都可以默认享受到「{s['scope_over']}」带来的便利。",
        "Misleading", "E4", "scope_swap",
        f"以“无论高低配/场景”刻意抹除前置条件，与官方限定「{s['scope_narrow']}」不符，属口径误导。",
        "adversarial_paraphrase",
    )
    _add(
        f"有分析文章指出，{bn} 的核心服务标准其实是「{s['scope_over']}」，而官方资料中关于前置条件的说明只是保守免责条款。",
        "Misleading", "E4", "scope_swap",
        f"刻意淡化官方硬性限定「{s['scope_narrow']}」并偷换为核心标准，构成误导。",
        "adversarial_paraphrase",
    )

    return out


def build_v2_production_splits(
    *,
    output_dir: Path,
    general_replay_ratio: float = 0.15,
    seed: int = 42,
) -> dict[str, Any]:
    """Generate v2 production splits: standard + messy hard-negative train/val + dual test benchmarks."""
    rng = random.Random(seed)
    standard_all: list[dict[str, Any]] = []
    hard_all: list[dict[str, Any]] = []

    for brand in ALL_BRANDS_V2:
        for item in generate_brand_samples(brand):
            item["hard_category"] = "standard_single_claim"
            standard_all.append(item)
        hard_all.extend(generate_hard_production_samples(brand))

    all_combined = standard_all + hard_all
    deduped, dedup_stats = deduplicate_samples(all_combined, near_dup_threshold=0.90)

    train_fc: list[dict[str, Any]] = []
    val_rows: list[dict[str, Any]] = []
    test_standard: list[dict[str, Any]] = []
    test_ood_hard: list[dict[str, Any]] = []

    for item in deduped:
        grp = item["split_group"]
        if grp == "train":
            train_fc.append(item)
        elif grp == "val":
            val_rows.append(item)
        else:
            if item.get("hard_category") == "standard_single_claim":
                test_standard.append(item)
            else:
                test_ood_hard.append(item)

    replay_count = int(round(len(train_fc) * max(0.0, min(0.3, general_replay_ratio))))
    replay_items = build_general_replay_samples(replay_count, seed=seed)
    train_v2 = list(train_fc) + replay_items
    rng.shuffle(train_v2)
    rng.shuffle(val_rows)
    rng.shuffle(test_standard)
    rng.shuffle(test_ood_hard)

    # Strict zero-brand-leakage assertion across all splits
    train_brands = {x["brand_code"] for x in train_fc}
    val_brands = {x["brand_code"] for x in val_rows}
    test_brands = {x["brand_code"] for x in (test_standard + test_ood_hard)}
    assert not (train_brands & test_brands)
    assert not (val_brands & test_brands)
    assert not (train_brands & val_brands)

    output_dir.mkdir(parents=True, exist_ok=True)
    file_map = {
        "train_v2.jsonl": train_v2,
        "val_v2.jsonl": val_rows,
        "test_ood_hard.jsonl": test_ood_hard,
    }
    for fname, rows in file_map.items():
        with (output_dir / fname).open("w", encoding="utf-8") as fh:
            for r in rows:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")

    def _dist(rows: Sequence[dict[str, Any]], key: str) -> dict[str, int]:
        d: dict[str, int] = {}
        for r in rows:
            val = str(r.get(key) or "general_replay")
            d[val] = d.get(val, 0) + 1
        return d

    manifest = {
        "version": "v2_production",
        "seed": seed,
        "dedup_stats": dedup_stats,
        "brand_groups": {
            "train": sorted(train_brands),
            "val": sorted(val_brands),
            "test": sorted(test_brands),
        },
        "zero_brand_leakage_verified": True,
        "counts": {
            "train_v2_total": len(train_v2),
            "train_v2_factcheck": len(train_fc),
            "train_v2_general_replay": len(replay_items),
            "val_v2": len(val_rows),
            "test_standard": len(test_standard),
            "test_ood_hard": len(test_ood_hard),
        },
        "label_distribution": {
            "train_v2": _dist(train_v2, "gold_verdict"),
            "val_v2": _dist(val_rows, "gold_verdict"),
            "test_ood_hard": _dist(test_ood_hard, "gold_verdict"),
        },
        "hard_category_distribution": {
            "train_v2": _dist(train_fc, "hard_category"),
            "test_ood_hard": _dist(test_ood_hard, "hard_category"),
        },
    }
    (output_dir / "manifest_v2.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return manifest
