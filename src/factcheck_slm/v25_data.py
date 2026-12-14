"""Counterfactual brand splits with randomized citations and claim-only diagnostics."""

from __future__ import annotations

import json
import random
from dataclasses import dataclass, replace
from typing import Any, Sequence

from factcheck_slm.data_pipeline import BrandProfile, _char_ngrams, build_general_replay_samples
from factcheck_slm.hard_data import ALL_BRANDS_V2, _pack
from factcheck_slm.schema import VALID_VERDICTS

Row = dict[str, Any]

NEW_BRANDS = (
    BrandProfile(
        "helix_robotics", "螺旋智检 Helix Robotics", "工业视觉检测", "test",
        (
            ("E1", "视觉检测站 HR-VIS-40 配备双路工业相机，标准视野宽度 400mm。"),
            ("E2", "线扫检测站 HR-LINE-8 采用 8K 线阵相机，支持编码器触发。"),
            ("E3", "现行质量认证为 QMS-HR-2026-52，旧证 QMS-HR-2023-16 已失效。"),
            ("E4", "反光件划痕识别仅在加装偏振光源后提供，标准套件不含该光源。"),
            ("E5", "支持 OPC UA 数据导出，整机质保 24 个月。"),
        ),
        dict(sku="HR-VIS-40", fake_sku="HR-VIS-90", valid_id="QMS-HR-2026-52",
             expired_id="QMS-HR-2023-16"),
    ),
    BrandProfile(
        "solaris_grid", "曜能电网 Solaris Grid", "工商业光伏逆变器", "test",
        (
            ("E1", "组串式逆变器 SG-PV-80 额定交流输出功率 80kW，支持八路 MPPT。"),
            ("E2", "屋顶逆变器 SG-RT-30 额定交流输出功率 30kW，防护等级 IP66。"),
            ("E3", "现行并网认证为 GRID-SG-2026-31，旧证 GRID-SG-2022-04 已废止。"),
            ("E4", "夜间无功补偿需选配控制模块并启用电网调度接口。"),
            ("E5", "提供五年标准质保，支持 RS-485 监控与远程告警。"),
        ),
        dict(sku="SG-PV-80", fake_sku="SG-PV-180", valid_id="GRID-SG-2026-31",
             expired_id="GRID-SG-2022-04"),
    ),
)

# Include secondary models mentioned outside the original product-line slot.
OTHER_MODELS = {
    "nebula_cloud": ("NC-A800-8X", "NC-Edge-L40"),
    "luma_brew": ("LB-OL-02",),
    "lumina_optics": ("LO-LIN-200", "LO-LIN-200-CL"),
    "ocean_relay": (),
    "granite_grid": ("GG-CONT-5000",),
    "verda_bio": ("VB-KIT-DNA",),
    "aegis_sec": ("AS-ZTNA-500H",),
    "axis_forge": ("AF-PAL-25", "AF-WELD-6"),
    "dew_craft": ("DC-ELE-02",),
    "aurora_lake": ("AL-VEC",),
    "volt_pulse": ("VP-DC-240",),
    "aero_mesh": ("AM-EX-40",),
    "nova_med": ("NM-CART-900",),
    "flux_pay": (),
    "helix_robotics": ("HR-LINE-8",),
    "solaris_grid": ("SG-RT-30",),
}


def _with_catalog(brand: BrandProfile) -> BrandProfile:
    models = "、".join((brand.specs["sku"], *OTHER_MODELS[brand.brand_code]))
    key, product_line = brand.facts[0]
    clause = f"官方在售主力型号仅限 {models}，无其他在售或未发布旗舰型号。"
    return replace(brand, facts=((key, product_line + clause), *brand.facts[1:]))


BRANDS = {b.brand_code: _with_catalog(b) for b in ALL_BRANDS_V2 + NEW_BRANDS}
FORMATS = (
    "markdown_table", "competitor_interleaved", "compound_multi_claim",
    "unit_equivalence", "boundary_nuance",
)

# Test uses procurement notes, quoted dialogue and transposed tables. Development
# uses supplier listings. Only the inserted assertion can depend on the verdict.
DEVELOPMENT = (
    "|供应方|业务范围|条款|\n|---|---|---|\n|{name}|{scope}|{term}|\n|松桥|直营|按单报价|",
    "松桥将报价拆成两档。{name}公布了针对{scope}的条款，其中{term}。松桥另有季度返利。",
    "{name}主营{industry}，在售型号有 {sku}，有效凭证包括 {cert}。对于{scope}，{term}。",
    "{name}参数换算表（适用于{scope}）：{term}。",
    "{name}合同约定，凡属{scope}，{term}。",
)
HELD_OUT = (
    "|核对项|远帆|{name}|\n|:--|:--|:--|\n|渠道|自营|{scope}|\n|回函摘录|面议|{term}|",
    "访谈摘记——远帆按年签单。谈及{scope}，{name}的答复是「{term}」。远帆则沿用上期方案。",
    "采购手记 / 我查到了 {cert} 这份有效文件，也核实了 {sku} 仍在售。"
    "{name}做的是{industry}，就{scope}而言，{term}。",
    "复核人问：「{name}在{scope}这一栏折算后怎么填？」经办人答：「{term}。」",
    "批注〔{name}〕本段涉及{scope}，原文写的是“{term}”。",
)


@dataclass(frozen=True)
class Term:
    source: str
    field: str
    value: str
    other: str
    error: str = "numeric_conflict"
    original: str = ""  # official value before conversion


def _conversion(source: str, field: str, n: int, unit: str, scale: str, target: str) -> Term:
    converted = n * int(scale)
    return Term(source, field, f"{converted}{target}", f"{converted * 10}{target}",
                original=f"{n}{unit}")


def _terms(brand: BrandProfile) -> dict[str, tuple[Term, ...]]:
    """Supplement each brand with fictional, channel-specific commercial terms."""
    spec = brand.specs
    test = brand.split_group == "test"
    n = 2 + sum(map(ord, brand.brand_code)) % 8
    catalog = Term("E1", "可预订的在售主力型号", spec["sku"], spec["fake_sku"], "fake_sku")
    cert = Term("E3", "所附有效凭证编号", spec["valid_id"], spec["expired_id"], "expired_id")
    if test:
        return {
            "markdown_table": (catalog, Term("E2", "对账周期", "14天", "15天"),
                               Term("E4", "结算折扣", "九折", "八折")),
            "competitor_interleaved": (cert, Term("E4", "分期笔数", "6笔", "3笔"),
                                       Term("E5", "回访间隔", "21天", "28天")),
            "compound_multi_claim": (Term("E5", "退订冷静期", "48小时", "24小时"),
                                     Term("E2", "账单留存期", "18个月", "12个月"),
                                     Term("E3", "纸质凭证份数", "2份", "3份")),
            "unit_equivalence": (
                _conversion("E4", "履约保证金", n, "万元", "10000", "元"),
                _conversion("E5", "受理时限", n, "小时", "60", "分钟"),
                _conversion("E2", "结款周期", n, "周", "7", "天"),
            ),
            "boundary_nuance": (Term("E4", "免息期", "60天", "90天"),
                                Term("E5", "补开票次数上限", "3次", "2次"),
                                Term("E2", "预付款比例", "25%", "20%")),
        }
    return {
        "markdown_table": (catalog, Term("E2", "起订量", "8件", "6件"),
                           Term("E5", "合同存档期", "3年", "5年"), Term("E4", "订金比例", "10%", "12%")),
        "competitor_interleaved": (cert, Term("E5", "投诉回复时限", "8小时", "4小时"),
                                   Term("E2", "报价有效期", "7天", "14天"), Term("E4", "满额返利率", "6%", "9%")),
        "compound_multi_claim": (Term("E3", "免费查档次数", "3次", "2次"),
                                 Term("E4", "尾款比例", "30%", "40%"),
                                 Term("E2", "改单费", "20元", "25元"),
                                 Term("E5", "续约宽限期", "15天", "30天")),
        "unit_equivalence": (
            _conversion("E2", "年度采购门槛", n, "万元", "10000", "元"),
            _conversion("E5", "单次咨询时长", n, "分钟", "60", "秒"),
            _conversion("E4", "授信期限", n, "年", "12", "个月"),
            _conversion("E3", "凭证下载窗口", n, "天", "24", "小时"),
        ),
        "boundary_nuance": (Term("E4", "最低签约期", "6个月", "9个月"),
                            Term("E5", "免费培训名额", "5人", "8人"),
                            Term("E3", "免费补寄次数", "1次", "2次"),
                            Term("E2", "单笔限购量", "10件", "20件")),
    }


# Complementary channels are disjoint. A policy for a different channel
# supplies no evidence for the claim, while a prerequisite narrows its scope.
CHANNELS = (
    ("直营订单", "经销订单", "金额满{}万元的"),
    ("新签客户", "续签客户", "合同期满{}个月的"),
    ("线下客户", "线上客户", "积分满{}千分的"),
    ("本地企业", "外地企业", "成立满{}年的"),
)
TEST_CHANNELS = (
    ("华东买家", "华南买家", "累计下单至少{}次的"),
    ("季度签约方", "年度签约方", "合作达{}年的"),
    ("总部直采单位", "分部代采单位", "采购额不低于{}万元的"),
    ("境内订户", "境外订户", "连续订阅达{}个月的"),
)


def _scenario(brand: BrandProfile, category: str, index: int, verdict: str):
    """Return the unshuffled source facts and the assertion for one minimal edit."""
    test = brand.split_group == "test"
    term = _terms(brand)[category][index]
    fmt = FORMATS.index(category)
    channels = TEST_CHANNELS if test else CHANNELS
    channel, unrelated, condition = channels[(fmt + index) % len(channels)]
    if (index + len(brand.brand_code)) % 2:
        channel, unrelated = unrelated, channel
    threshold = 1 + (len(brand.brand_code) + fmt + index) % 7
    scope = condition.format(threshold) + channel
    subject = scope
    claimed = term.value
    official = term.original or term.value
    error = "none"
    reason = f"对{scope}，{term.field}为{official}。"
    if term.original:
        reason = f"{official}等于{term.value}，符合{scope}的约定。"
    if verdict == "Contradicted":
        error = term.error
        if error == "fake_sku":
            claimed = term.other
            reason = f"在售主力型号清单明确排除了{claimed}。"
        elif error == "expired_id":
            claimed = term.other
            reason = f"{claimed}已失效，不能作有效凭证。"
        elif term.original:
            claimed = term.other
            reason = f"{official}折合{term.value}，与{claimed}相差十倍。"
        else:
            official = term.other
            reason = f"对{scope}，{term.field}为{official}，与{claimed}不符。"
    elif verdict == "Misleading":
        subject = condition.format(threshold + 1) + channel
        error = "overgeneralization"
        reason = f"该条款仅适用于{subject}，声明扩大了范围。"
    elif verdict == "Unverifiable":
        subject = condition.format(threshold) + unrelated
        error = "uncovered"
        reason = f"未说明{scope}的{term.field}。"

    facts = dict(brand.facts)
    facts[term.source] += f"针对{subject}，{term.field}为{official}。"
    template = (HELD_OUT if test else DEVELOPMENT)[fmt]
    claim = template.format(name=brand.brand_name, industry=brand.industry, scope=scope,
                            sku=brand.specs["sku"], cert=brand.specs["valid_id"],
                            term=f"{term.field}为{claimed}")
    return facts, term.source, claim, error, reason


def _quartet(brand: BrandProfile, category: str, index: int, rng: random.Random):
    group = f"v25_{brand.brand_code}_{category}_{index}"
    for verdict in VALID_VERDICTS:
        facts, key, claim, error, reason = _scenario(brand, category, index, verdict)
        order = list(facts)
        rng.shuffle(order)
        slots = {source: f"E{i}" for i, source in enumerate(order, 1)}
        displayed = tuple((slots[k], facts[k]) for k in order)
        row = _pack(
            brand=replace(brand, facts=displayed), sample_id=f"{group}_{rng.getrandbits(48):012x}",
            claim=claim, verdict=verdict, evidence_id="NONE" if verdict == "Unverifiable" else slots[key],
            error_type=error, rationale=reason, hard_category=category,
        )
        row.update(counterfactual_id=group, term_index=index, fact_key=key)
        yield row


def audit_evidence_grounding(rows: Sequence[Row]) -> dict[str, int]:
    """Reconstruct each v2.5 scenario independently of the stored slot and fact key."""
    checked = cited = 0
    for row in rows:
        if row["sample_type"] == "general_replay":
            continue
        verdict = row["gold_verdict"]
        brand = BRANDS[row["brand_code"]]
        facts, key, claim, error, reason = _scenario(
            brand, row["hard_category"], row["term_index"], verdict
        )
        lines = row["truth_base"].splitlines()
        slots = {}
        for i, line in enumerate(lines, 1):
            prefix = f"[E{i}] "
            if not line.startswith(prefix):
                raise ValueError(f"{row['id']}: invalid slot {i}")
            slots[f"E{i}"] = line[len(prefix):]
        if (sorted(slots.values()) != sorted(facts.values()) or row["fact_key"] != key
                or row["claim"] != claim or verdict not in VALID_VERDICTS
                or row["gold_error_type"] != error or row["gold_rationale"] != reason):
            raise ValueError(f"{row['id']}: scenario mismatch")
        evidence = row["gold_evidence_id"]
        if verdict == "Unverifiable":
            valid = evidence == "NONE"
        else:
            valid = slots.get(evidence) == facts[key]
            cited += 1
        if not valid:
            raise ValueError(f"{row['id']}: incorrect citation {evidence}")
        checked += 1
    return {"checked": checked, "cited": cited, "none": checked - cited}


def _replay(seed: int) -> list[Row]:
    # The original six tasks have six distinct prefixes. Supplement them
    # with 72 independently checkable inputs instead of cycling the prompts.
    rows = build_general_replay_samples(36, seed=seed)
    rng = random.Random(seed)
    for i in range(1, 25):
        price = rng.randint(11, 95)
        numbers = rng.sample(range(100), 5)
        month = rng.randint(1, 12)
        tasks = [
            (f"每盒{price}元，采购{i}盒。用 total 字段给出总价。", {"total": price * i}),
            (f"将{numbers}按升序排列，结果放在 sorted 数组中。", {"sorted": sorted(numbers)}),
            (f"把2025年{month}月{i}日转成 YYYY-MM-DD，字段为 date。", {"date": f"2025-{month:02}-{i:02}"}),
        ]
        for prompt, answer in tasks:
            messages = [
                {"role": "system", "content": "根据要求只输出单行 JSON。"},
                {"role": "user", "content": prompt},
                {"role": "assistant", "content": json.dumps(answer, separators=(",", ":"))},
            ]
            rows.append(dict(rows[0], id=f"general_replay_{len(rows)+1:03d}", claim=prompt, messages=messages))
    return rows


def build_v25_splits(seed: int = 42) -> dict[str, list[Row]]:
    rng = random.Random(seed)
    splits = {"train": [], "val": [], "test": []}
    test_index = 0
    for brand in BRANDS.values():
        test = brand.split_group == "test"
        for i, category in enumerate(FORMATS):
            # Rotate the two extra quartets so every held-out format has 48 rows.
            count = 2 + ((i - test_index) % 5 < 2) if test else 4
            for j in range(count):
                splits[brand.split_group].extend(_quartet(brand, category, j, rng))
        test_index += test
    splits["train"].extend(_replay(seed))
    for rows in splits.values():
        rng.shuffle(rows)
    return {name: splits[group] for name, group in (
        ("train_v25", "train"), ("val_v25", "val"), ("test_v25_antishortcut", "test")
    )}


def evaluate_claim_only_shortcut(train_rows: Sequence[Row], test_rows: Sequence[Row]) -> dict[str, float]:
    """Exact Jaccard 1-NN, ties resolved by input order. All scores are fractions."""
    train = [(r, _char_ngrams(r["claim"])) for r in train_rows if r["sample_type"] == "factcheck"]
    tests = [r for r in test_rows if r["sample_type"] == "factcheck"]
    if not train or not tests:
        raise ValueError("Need factcheck rows on both sides")
    predictions = []
    for row in tests:
        grams = _char_ngrams(row["claim"])

        def similarity(item):
            other = item[1]
            common = len(grams & other)
            return common / max(1, len(grams) + len(other) - common)

        predictions.append(max(train, key=similarity)[0])

    f1 = []
    for label in VALID_VERDICTS:
        actual = sum(r["gold_verdict"] == label for r in tests)
        predicted = sum(r["gold_verdict"] == label for r in predictions)
        tp = sum(r["gold_verdict"] == p["gold_verdict"] == label for r, p in zip(tests, predictions))
        f1.append(2 * tp / max(1, actual + predicted))

    def accuracy(cited_only: bool) -> float:
        matches = [r["gold_evidence_id"] == p["gold_evidence_id"]
                   for r, p in zip(tests, predictions) if not cited_only or r["gold_evidence_id"] != "NONE"]
        return sum(matches) / max(1, len(matches))

    return {"macro_f1": sum(f1) / len(f1), "evidence_id_accuracy": accuracy(False),
            "cited_evidence_id_accuracy": accuracy(True)}
