#!/usr/bin/env python3
"""Build Step 2 from the project's prepared Hugging Face Arrow cache, offline."""

from __future__ import annotations

import json
import os
import random
import sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

import pyarrow as pa

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from factcheck_slm.data_pipeline import BrandProfile
from factcheck_slm.hard_data import _pack
from factcheck_slm.v25_data import (
    Row, audit_evidence_grounding, build_v25_splits, evaluate_claim_only_shortcut,
)

OUT = ROOT / "data/splits"
CACHE = Path(os.environ.get("HF_HOME", ROOT / "hf_cache")) / "datasets"
SEED = 42
LABELS = {"SUPPORTS": "Supported", "REFUTES": "Contradicted", "NOT ENOUGH INFO": "Unverifiable"}
NAMES = {"ext_fever": "FEVER Public Benchmark", "ext_vitaminc": "VitaminC Counterfactual Benchmark"}


def cached(dataset: str, split: str, config: str = "default") -> tuple[list[Row], dict]:
    folder = CACHE / dataset.replace("/", "___") / config
    filename = f"{dataset.split('/')[-1]}-{split}.arrow"
    paths = list(folder.glob(f"*/*/{filename}"))
    if len(paths) != 1:
        raise ValueError(f"Expected one prepared {filename} under {folder}, found {paths}")
    path = paths[0]
    with pa.memory_map(str(path)) as source:
        records = pa.ipc.open_stream(source).read_all().to_pylist()
    return records, dict(dataset=dataset, config=config, split=split, revision=path.parent.name)


def public_row(code: str, uid: str, claim: str, evidence: str, label: str) -> Row:
    if not claim.strip() or not evidence.strip():
        raise ValueError(f"Missing text for {uid}")
    verdict = LABELS[label]
    slot = "E1"
    brand = BrandProfile(code, NAMES[code], "public", "test", ((slot, evidence),), {})
    # These corpora supervise verdicts only. Do not infer a numeric conflict
    # or invent an explanation for an arbitrary textual refutation.
    row = _pack(
        brand=brand, sample_id=f"{code}_{uid}", claim=claim, verdict=verdict,
        evidence_id="NONE" if verdict == "Unverifiable" else slot,
        error_type="uncovered" if verdict == "Unverifiable" else "none",
        rationale="", hard_category=code,
    )
    row.update(source_id=uid, source_label=label)
    return row


def fever() -> tuple[list[Row], dict]:
    source, meta = cached("pietrolesci/nli_fever", "dev")
    meta.update(label_mapping=LABELS, claim_column="premise", evidence_column="hypothesis",
                label_column="fever_gold_label")
    groups = defaultdict(list)
    for r in source:
        if r["premise"].strip() and r["hypothesis"].strip():
            groups[r["fever_gold_label"]].append(r)
    rng = random.Random(SEED)
    rows = [public_row("ext_fever", r["fid"], r["premise"], r["hypothesis"], label)
            for label in LABELS for r in rng.sample(groups[label], 70)]
    rng.shuffle(rows)
    return rows, meta


def vitaminc() -> tuple[list[Row], dict]:
    source, meta = cached("tals/vitaminc", "test")
    groups = defaultdict(list)
    for r in source:
        if r["case_id"] and r["claim"].strip() and r["evidence"].strip():
            groups[r["case_id"], r["claim"]].append(r)
    candidates = defaultdict(list)
    for group in groups.values():
        for a, b in combinations(group, 2):
            if a["label"] != b["label"] and a["evidence"].strip() != b["evidence"].strip():
                candidates[frozenset((a["label"], b["label"]))].append((a, b))

    # Every pair except REFUTES/NEI contributes exactly one SUPPORTS row.
    # Allocate scarce cases first, then split the remaining quota evenly.
    s, r, u = LABELS
    rare = candidates[frozenset((r, u))]
    available = len({a["case_id"] for a, b in rare})
    nr = min(33, available)
    ns = (101 - nr) // 2
    rng = random.Random(SEED)
    cases, claims = set(), set()
    rows = []
    for pool, quota in [(rare, nr), (candidates[frozenset((s, r))], ns),
                        (candidates[frozenset((s, u))], 100 - nr - ns)]:
        rng.shuffle(pool)
        for pair in pool:
            if quota == 0:
                break
            case, claim = pair[0]["case_id"], pair[0]["claim"]
            if case in cases or claim in claims:
                continue
            cases.add(case)
            claims.add(claim)
            for item in pair:
                row = public_row("ext_vitaminc", item["unique_id"], claim, item["evidence"], item["label"])
                row["case_id"] = case
                rows.append(row)
            quota -= 1
        if quota:
            raise ValueError("Insufficient distinct VitaminC pairs")
    counts = Counter(row["gold_verdict"] for row in rows)
    weights = {label: len(rows) / (3 * count) for label, count in counts.items()}
    meta.update(label_mapping=LABELS, pairs=len(cases), refutes_nei_cases_available=available,
                class_weights=weights, balance="Closest feasible counts for 100 distinct same-claim cases")
    rng.shuffle(rows)
    return rows, meta


def gsm8k() -> tuple[list[Row], dict]:
    source, meta = cached("openai/gsm8k", "test", "main")
    rows = []
    for i in random.Random(SEED).sample(range(len(source)), 50):
        item = source[i]
        solution = item["answer"]
        _, delimiter, answer = solution.rpartition("####")
        if not delimiter or not answer.strip():
            raise ValueError(f"Missing GSM8K answer at {i}")
        rows.append(dict(id=f"gsm8k_test_{i}", question=item["question"],
                         gold_answer=answer.strip().replace(",", ""), raw_solution=solution))
    return rows, meta


def read(name: str) -> list[Row]:
    with (OUT / f"{name}.jsonl").open(encoding="utf-8") as stream:
        return [json.loads(line) for line in stream]


def main() -> None:
    splits = build_v25_splits(SEED)
    audits = {k: audit_evidence_grounding(rows) for k, rows in splits.items()}
    brands = {k: sorted({r["brand_code"] for r in rows if r["sample_type"] == "factcheck"})
              for k, rows in splits.items()}
    if any(set(a).intersection(b) for a, b in combinations(brands.values(), 2)):
        raise ValueError("Overlapping brand groups")
    scores = {}
    for train, test in [("train", "test"), ("train_v2", "test_ood_hard"),
                        ("train_v25", "test_v25_antishortcut")]:
        training = splits[train] if train in splits else read(train)
        testing = splits[test] if test in splits else read(test)
        scores[test] = {"train_split": train, **evaluate_claim_only_shortcut(training, testing)}
    new = scores["test_v25_antishortcut"]
    if new["macro_f1"] > .40 or max(new["evidence_id_accuracy"], new["cited_evidence_id_accuracy"]) > .30:
        raise ValueError(f"Claim-only threshold exceeded: {new}")

    external = {}
    for name, extract in [("ext_fever_210", fever), ("ext_vitaminc_200", vitaminc), ("ext_gsm8k_50", gsm8k)]:
        splits[name], external[name] = extract()
    manifest = {
        "version": "v2.5", "seed": SEED, "brand_groups": brands,
        "counts": {k: len(rows) for k, rows in splits.items()},
        "label_distribution": {k: Counter(r["gold_verdict"] or "general_replay" for r in rows)
                               for k, rows in splits.items() if "gold_verdict" in rows[0]},
        "hard_category_distribution": {k: Counter(r["hard_category"] for r in splits[k]
                                                  if r["sample_type"] == "factcheck") for k in brands},
        "evidence_grounding": audits,
        "claim_only_shortcut": scores,
        "shortcut_method": "Lowercase non-whitespace character trigram Jaccard 1-NN, first tie, "
                           "factcheck only, fractions. evidence_id_accuracy includes NONE.",
        "external": external,
    }
    for name, rows in splits.items():
        with (OUT / f"{name}.jsonl").open("w", encoding="utf-8") as stream:
            for row in rows:
                stream.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")) + "\n")
    summary = json.dumps(manifest, ensure_ascii=False, indent=2)
    (OUT / "manifest_v25.json").write_text(summary + "\n", encoding="utf-8")
    print(summary)


if __name__ == "__main__":
    main()
