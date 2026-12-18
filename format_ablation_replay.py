"""Pure-CPU verification of all 5,040 format-ablation records (S0 vs S1, primary strict + 2 post-hoc diagnostics)."""
from collections import Counter, defaultdict
from pathlib import Path
import json


def main() -> int:
    root = Path(__file__).resolve().parent
    exp = json.loads((root / "expected_format_ablation_points.json").read_text(encoding="utf-8"))
    rows = []
    with (root / "data/format_ablation_scored_records.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    assert len(rows) == 5040, len(rows)

    summary = {}
    for arm in ("S0", "S1"):
        sub = [r for r in rows if r["arm"] == arm]
        assert len(sub) == 2520
        sp = sum(r["parseable"] for r in sub)
        sc = sum(r["strict_correct"] for r in sub)
        np_ = sum(r["posthoc_single_newline_parseable"] for r in sub)
        nc = sum(r["posthoc_single_newline_correct"] for r in sub)
        rp = sum(r["posthoc_relaxed_last_tag_parseable"] for r in sub)
        rc = sum(r["posthoc_relaxed_last_tag_correct"] for r in sub)
        bc = Counter(r["unparsed_bucket"] for r in sub)
        ref = exp["posthoc_diagnostics_reference"][arm]
        assert sp == ref["strict_parse"] and sc == ref["strict_correct"], (arm, sp, sc, ref)
        assert np_ == ref["single_newline_parse"] and nc == ref["single_newline_correct"], (arm, np_, nc, ref)
        assert rp == ref["relaxed_last_tag_parse"] and rc == ref["relaxed_last_tag_correct"], (arm, rp, rc, ref)
        assert bc["U1_missing_ans"] == ref["U1_missing_ans"], (arm, bc)
        u2_tot = bc["U2_inline_single_tag"] + bc["U2_inline_multi_tag"]
        assert u2_tot == ref["U2_inline_total"], (arm, u2_tot, bc)
        if arm == "S1":
            assert bc["U2_inline_single_tag"] == ref["U2_inline_single_tag"]
            assert bc["U2_inline_multi_tag"] == ref["U2_inline_multi_tag"]
        summary[arm] = {
            "strict_parse_pct": round(sp / 2520 * 100, 2),
            "strict_acc_pct": round(sc / 2520 * 100, 2),
            "posthoc_single_newline_acc_pct": round(nc / 2520 * 100, 2),
            "posthoc_relaxed_last_tag_acc_pct": round(rc / 2520 * 100, 2),
            "U1_missing_ans": bc["U1_missing_ans"],
            "U2_inline_total": u2_tot,
        }

    # Exact paired primary point differences (two-seed item means)
    by_m_i = defaultdict(list)
    for r in rows:
        by_m_i[(r["model"], r["item_id"])].append(r)
    items = sorted({r["item_id"] for r in rows})
    assert len(items) == 126
    for metric, key in (("parseable", "parseable"), ("accuracy", "strict_correct")):
        s0_item = [
            0.5 * (sum(x[key] for x in by_m_i[("S0_seed102", i)]) + sum(x[key] for x in by_m_i[("S0_seed2026", i)])) / 10.0
            for i in items
        ]
        s1_item = [
            0.5 * (sum(x[key] for x in by_m_i[("S1_seed102", i)]) + sum(x[key] for x in by_m_i[("S1_seed2026", i)])) / 10.0
            for i in items
        ]
        diff = sum(b - a for a, b in zip(s0_item, s1_item)) / len(items)
        ref_c = [x for x in exp["primary_contrasts"] if x["contrast"] == "S1-S0_two_seed_mean" and x["metric"] == metric][0]
        assert abs(diff - ref_c["difference"]) < 1e-12, (metric, diff, ref_c["difference"])

    print(json.dumps({"format_ablation_verified_rows": 5040, "summary": summary, "passed": True}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
