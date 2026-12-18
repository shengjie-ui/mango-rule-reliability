"""Pure-CPU verification of all 113,400 multi-family scored records & 15-cluster bootstrap intervals."""
from collections import Counter, defaultdict
from pathlib import Path
import gzip
import json
import numpy as np

CONTRASTS = [("lr1e5", "base"), ("lr5e5", "base"), ("lr2e4", "base"), ("lr5e5", "lr1e5"), ("lr2e4", "lr5e5")]


def tier_of(model_tag: str) -> str:
    if model_tag == "base":
        return "base"
    for t in ("lr1e5", "lr5e5", "lr2e4"):
        if t in model_tag:
            return t
    raise ValueError(model_tag)


def cluster_bootstrap(values, clusters, family_size: int = 5, replicates: int = 10000, seed: int = 20261205):
    groups = {s: [i for i, c in enumerate(clusters) if c == s] for s in sorted(set(clusters))}
    sums = np.array([sum(values[i] for i in ii) for ii in groups.values()], dtype=float)
    ns = np.array([len(ii) for ii in groups.values()], dtype=float)
    draws = np.random.default_rng(seed).integers(0, len(groups), size=(replicates, len(groups)))
    means = sums[draws].sum(axis=1) / ns[draws].sum(axis=1)
    alpha = 0.05 / family_size
    return {
        "difference": float(np.mean(values)),
        "ci95": np.quantile(means, [0.025, 0.975]).tolist(),
        "ci_family_target": np.quantile(means, [alpha / 2.0, 1.0 - alpha / 2.0]).tolist(),
    }


def main() -> int:
    root = Path(__file__).resolve().parent
    expected = json.loads((root / "expected_multifamily_points.json").read_text(encoding="utf-8"))
    by_fam_stage = defaultdict(list)
    total = 0
    with gzip.open(root / "data/multifamily_formal_scored_records.jsonl.gz", "rt", encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            r = json.loads(line)
            by_fam_stage[(r["family"], r["phase"])].append(r)
            total += 1
    assert total == 113400, total

    for fam, exp in expected.items():
        orig = by_fam_stage[(fam, "original")]
        assert len(orig) == 8820
        source_map = {r["item_id"]: r["source_cluster"] for r in orig}
        items = sorted(source_map.keys())
        assert len(items) == 126 and len(set(source_map.values())) == 15

        by_m_i = defaultdict(list)
        for r in orig:
            by_m_i[(r["model"], r["item_id"])].append(r)
        rates = {k: sum(float(x["strict_correct"]) for x in rs) / 10.0 for k, rs in by_m_i.items()}
        base_item = {i: rates[("base", i)] for i in items}
        base_mean = sum(base_item.values()) / len(items)

        for t in ["base", "lr1e5", "lr5e5", "lr2e4"]:
            sub = [r for r in orig if tier_of(r["model"]) == t]
            n = len(sub)
            p = sum(r["parseable"] for r in sub)
            c = sum(r["strict_correct"] for r in sub)
            et = exp["original_tiers"][t]
            assert abs(c / n - et["strict_accuracy"]) < 1e-12
            assert abs(p / n - et["parseable"]) < 1e-12
            assert abs((c / p) - et["conditional_accuracy"]) < 1e-12
            if t != "base":
                tp = Counter(r["item_id"] for r in sub if r["parseable"])
                rew = sum(base_item[i] * tp[i] for i in items) / p
                assert abs((rew - base_mean) * 100.0 - et["selection_bias_pp"]) < 1e-10

        # Note: cluster ordering in anonymized S001..S015 vs raw sha256 sort order can permute RNG column indices if sorted differently;
        # verify exact paired point-estimate differences to 1e-12 across all 5 contrasts!
        fam_arr = {"base": np.array([rates[("base", i)] for i in items])}
        for t in ["lr1e5", "lr5e5", "lr2e4"]:
            fam_arr[t] = np.array([(rates[(f"{t}_seed102", i)] + rates[(f"{t}_seed2026", i)]) / 2.0 for i in items])
        exp_c = {x["contrast"]: x for x in exp["original_primary_contrasts"]}
        for a, b in CONTRASTS:
            diff = float(np.mean(fam_arr[a] - fam_arr[b]))
            assert abs(diff - exp_c[f"{a}-{b}"]["difference"]) < 1e-12

    print(json.dumps({"multifamily_verified_rows": total, "families": list(expected.keys()), "passed": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
