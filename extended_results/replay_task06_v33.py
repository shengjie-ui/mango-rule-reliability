"""Offline pure-CPU verifier reproducing all Task #06 (v4.7.0) second-seed TA-184 (seed2026)
early-stopping & formal runs and S2 full 3-token '\n答案：' unmasking runs."""
import gzip
import json
from pathlib import Path

EXT = Path(__file__).resolve().parent


def main():
    summary = json.loads((EXT / "task06_v33_ta184_seed2026_and_s2_unmasked_summary.json").read_text("utf-8"))
    with gzip.open(EXT / "task06_v33_ta184_seed2026_and_s2_unmasked_scored.jsonl.gz", "rt", encoding="utf-8") as fh:
        rows = [json.loads(ln) for ln in fh if ln.strip()]
    assert len(rows) == summary["total_task06_rows"], (len(rows), summary["total_task06_rows"])

    checked_jobs = 0
    for bucket in ("eval_runs", "dev_early_stop"):
        for jk, meta in summary[bucket].items():
            if jk.endswith("__selected"):
                continue
            sub = [r for r in rows if r["bucket"] == bucket and r["job_key"] == jk]
            n = meta["n"]
            assert len(sub) == n, (jk, len(sub), n)
            sp = round(sum(bool(r["strict_parseable"]) for r in sub) / n * 100, 2)
            sa = round(sum(bool(r["strict_correct"]) for r in sub) / n * 100, 2)
            nl = round(sum(bool(r["single_nl_correct"]) for r in sub) / n * 100, 2)
            assert abs(sp - meta["strict_parse_pct"]) <= 0.01, (jk, sp, meta["strict_parse_pct"])
            assert abs(sa - meta["strict_acc_pct"]) <= 0.01, (jk, sa, meta["strict_acc_pct"])
            assert abs(nl - meta["repaired_acc_pct"]) <= 0.01, (jk, nl, meta["repaired_acc_pct"])
            if meta.get("decoupled_acc_pct") is not None:
                da = round(sum(bool(r["decoupled_correct"]) for r in sub) / n * 100, 2)
                assert abs(da - meta["decoupled_acc_pct"]) <= 0.01, (jk, da, meta["decoupled_acc_pct"])
            checked_jobs += 1

    print(json.dumps({
        "passed": True,
        "task06_verified_jobs": checked_jobs,
        "task06_verified_rows": len(rows),
        "raw_text_included": False,
        "GPU_calls": 0,
    }))


if __name__ == "__main__":
    main()
