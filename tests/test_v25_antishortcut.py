"""Check the materialized Step 2 files without needing the HF cache in CI."""

import json
import re
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import pytest

from factcheck_slm.hard_data import ALL_BRANDS_V2
from factcheck_slm.schema import VALID_VERDICTS, format_chat_messages
from factcheck_slm.v25_data import (
    FORMATS, audit_evidence_grounding, build_v25_splits, evaluate_claim_only_shortcut,
)

DATA = Path(__file__).resolve().parents[1] / "data/splits"
TRAIN, VAL, TEST = "train_v25", "val_v25", "test_v25_antishortcut"


def read(name):
    with (DATA / f"{name}.jsonl").open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


@pytest.fixture(scope="module")
def manifest():
    return json.loads((DATA / "manifest_v25.json").read_text(encoding="utf-8"))


def test_v25_reproducible_brand_holdout(manifest):
    splits = build_v25_splits(seed=42)
    groups = []
    for name, split, count in [(TRAIN, "train", 828), (VAL, "val", 160), (TEST, "test", 240)]:
        rows = read(name)
        assert rows == splits[name]
        assert len(rows) == count == manifest["counts"][name]
        assert len({r["id"] for r in rows}) == count
        brands = Counter(r["brand_code"] for r in rows if r["sample_type"] == "factcheck")
        expected = {b.brand_code for b in ALL_BRANDS_V2 if b.split_group == split}
        if split == "test":
            expected.update({"helix_robotics", "solaris_grid"})
        assert brands == {b: 48 if split == "test" else 80 for b in expected}
        groups.append(set(brands))
    assert all(a.isdisjoint(b) for a, b in combinations(groups, 2))
    replay = [r["claim"] for r in splits[TRAIN] if r["sample_type"] == "general_replay"]
    assert len(replay) == len(set(replay)) == 108


@pytest.mark.parametrize("name", [TRAIN, VAL, TEST])
def test_grounding_and_targets(name, manifest):
    rows = read(name)
    audit = audit_evidence_grounding(rows)
    assert audit == manifest["evidence_grounding"][name]
    assert audit["checked"] == sum(r["sample_type"] == "factcheck" for r in rows)
    assert audit["none"] * 4 == audit["checked"]
    for row in rows:
        target = row["messages"][-1]["content"]
        assert json.dumps(json.loads(target), ensure_ascii=False, separators=(",", ":")) == target
        if row["sample_type"] == "general_replay":
            continue
        assert "官方在售主力型号仅限" in row["truth_base"]
        assert json.loads(target) == {k: row[f"gold_{k}"] for k in (
            "verdict", "evidence_id", "error_type", "rationale")}
        assert row["messages"] == format_chat_messages(
            brand_name=row["brand_name"], truth_base=row["truth_base"], claim=row["claim"],
            verdict_json=target)
    assert {r["gold_evidence_id"] for r in rows if r["sample_type"] == "factcheck"} == {
        "E1", "E2", "E3", "E4", "E5", "NONE"}


def test_auditor_rejects_wrong_real_slot_and_altered_fact():
    rows = read(TEST)
    cited = next(r for r in rows if r["gold_verdict"] == "Supported")
    unknown = next(r for r in rows if r["gold_verdict"] == "Unverifiable")
    other = "E2" if cited["gold_evidence_id"] == "E1" else "E1"
    for bad in [dict(cited, gold_evidence_id=other), dict(unknown, gold_evidence_id="E3"),
                dict(cited, truth_base=cited["truth_base"].replace("。", "！", 1))]:
        with pytest.raises(ValueError):
            audit_evidence_grounding([bad])


@pytest.mark.parametrize("name,per_label", [(TRAIN, 180), (VAL, 40), (TEST, 60)])
def test_four_way_minimal_edits(name, per_label):
    groups = defaultdict(dict)
    counts = Counter()
    for row in read(name):
        if row["sample_type"] == "factcheck":
            counts[row["hard_category"], row["gold_verdict"]] += 1
            groups[row["counterfactual_id"]][row["gold_verdict"]] = row
    assert counts == {(fmt, label): per_label // 5 for fmt in FORMATS for label in VALID_VERDICTS}
    assert len(groups) == per_label
    for group in groups.values():
        assert set(group) == set(VALID_VERDICTS)
        positive = group["Supported"]
        negative = group["Contradicted"]
        assert positive["claim"] == group["Misleading"]["claim"] == group["Unverifiable"]["claim"]
        if positive["hard_category"] == "unit_equivalence":
            pattern = r"为(\d+)(元|秒|个月|小时|分钟|天)"
            value = re.search(pattern, positive["claim"])
            assert positive["claim"].replace(value[0], f"为{10 * int(value[1])}{value[2]}") == negative["claim"]
        elif negative["gold_error_type"] in {"fake_sku", "expired_id"}:
            assert positive["claim"] != negative["claim"]
        else:
            assert positive["claim"] == negative["claim"]


def test_claim_only_diagnostics(manifest):
    for train, test in [("train", "test"), ("train_v2", "test_ood_hard"), (TRAIN, TEST)]:
        scores = evaluate_claim_only_shortcut(read(train), read(test))
        assert manifest["claim_only_shortcut"][test] == dict(train_split=train, **scores)
        if test == TEST:
            assert scores["macro_f1"] <= .40
            assert scores["evidence_id_accuracy"] <= .30
            assert scores["cited_evidence_id_accuracy"] <= .30


@pytest.mark.parametrize("name,counts", [
    ("ext_fever_210", (70, 70, 70)), ("ext_vitaminc_200", (81, 60, 59)),
])
def test_external_factcheck(name, counts, manifest):
    rows = read(name)
    labels = {"SUPPORTS": "Supported", "REFUTES": "Contradicted", "NOT ENOUGH INFO": "Unverifiable"}
    meta = manifest["external"][name]
    assert meta["label_mapping"] == labels
    assert len(rows) == len({r["source_id"] for r in rows}) == manifest["counts"][name]
    distribution = Counter(r["gold_verdict"] for r in rows)
    assert distribution == dict(zip(labels.values(), counts)) == manifest["label_distribution"][name]
    for row in rows:
        assert row["sample_type"] == "factcheck"
        assert row["brand_code"] == name.rsplit("_", 1)[0]
        assert row["claim"].strip() and row["truth_base"].startswith("[E1] ") and row["truth_base"][5:].strip()
        assert labels[row["source_label"]] == row["gold_verdict"]
        assert row["gold_evidence_id"] == ("NONE" if row["gold_verdict"] == "Unverifiable" else "E1")
    if name == "ext_vitaminc_200":
        pairs = defaultdict(list)
        for row in rows:
            pairs[row["case_id"]].append(row)
        assert len(pairs) == len({r["claim"] for r in rows}) == 100
        for a, b in pairs.values():
            assert a["claim"] == b["claim"]
            assert a["truth_base"] != b["truth_base"]
            assert a["gold_verdict"] != b["gold_verdict"]
        assert distribution["Supported"] == 100 - meta["refutes_nei_cases_available"]
        for label, count in distribution.items():
            assert count * meta["class_weights"][label] == pytest.approx(200 / 3)


def test_gsm8k(manifest):
    rows = read("ext_gsm8k_50")
    assert len(rows) == len({r["id"] for r in rows}) == manifest["counts"]["ext_gsm8k_50"] == 50
    for row in rows:
        assert set(row) == {"id", "question", "gold_answer", "raw_solution"}
        assert row["question"].strip() and row["gold_answer"]
        assert row["raw_solution"].split("####")[1].strip().replace(",", "") == row["gold_answer"]
