"""Offline CPU verifier reproducing Task #01 (10,584 runs) and Task #02 (2,520 runs) summary points."""
import gzip
import json
from collections import Counter
from pathlib import Path

EXT = Path(__file__).resolve().parent


def main():
    s01 = json.loads((EXT / "task01_answer_only_summary.json").read_text("utf-8"))
    with gzip.open(EXT / "task01_answer_only_scored.jsonl.gz", "rt", encoding="utf-8") as fh:
        r01 = [json.loads(ln) for ln in fh if ln.strip()]
    assert len(r01) == 10584
    for fam, arms in s01["models"].items():
        for arm, block in arms.items():
            for tier, stats in block["tiers"].items():
                sub = [x for x in r01 if x["family"] == fam and x["arm"] == arm and x["tier"] == tier]
                assert len(sub) == stats["n"], (fam, arm, tier, len(sub), stats["n"])
                acc = round(sum(bool(x["strict_correct"]) for x in sub) / len(sub) * 100, 2)
                assert abs(acc - stats["strict_acc_pct"]) <= 0.01, (fam, arm, tier, acc, stats["strict_acc_pct"])

    s02 = json.loads((EXT / "task02_qwen2b_s0_s1_summary.json").read_text("utf-8"))
    with gzip.open(EXT / "task02_qwen2b_s0_s1_scored.jsonl.gz", "rt", encoding="utf-8") as fh:
        r02 = [json.loads(ln) for ln in fh if ln.strip()]
    assert len(r02) == 2520
    for arm in ("S0", "S1"):
        sub = [x for x in r02 if x["arm"] == arm]
        assert len(sub) == 1260
        for metric in ("strict_parseable", "strict_correct", "posthoc_single_newline_correct", "posthoc_relaxed_last_tag_correct"):
            val = round(sum(bool(x[metric]) for x in sub) / len(sub) * 100, 2)
            assert abs(val - s02["arm_stats"][arm][metric]) <= 0.01, (arm, metric, val)
        assert dict(Counter(x["bucket"] for x in sub)) == s02["arm_stats"][arm]["buckets"]

    print(json.dumps({
        "passed": True,
        "task01_verified_rows": len(r01),
        "task02_verified_rows": len(r02),
        "raw_text_included": False,
        "GPU_calls": 0,
    }))


if __name__ == "__main__":
    main()
