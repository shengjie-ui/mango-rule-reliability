"""Offline pure-CPU verifier reproducing all Task #05 (v4.6.0) 2-shot baselines, Qwen3.5-2B seed102
Epoch 1-3 early-stopping parity, and G=15 point estimates."""
import gzip
import json
from pathlib import Path

EXT = Path(__file__).resolve().parent


def main():
    summary = json.loads((EXT / "task05_v32_2shot_seedparity_vram_ops_summary.json").read_text("utf-8"))
    with gzip.open(EXT / "task05_v32_2shot_seedparity_vram_ops_scored.jsonl.gz", "rt", encoding="utf-8") as fh:
        rows = [json.loads(ln) for ln in fh if ln.strip()]
    assert len(rows) == summary["total_task05_rows"], (len(rows), summary["total_task05_rows"])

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
        "task05_verified_jobs": checked_jobs,
        "task05_verified_rows": len(rows),
        "raw_text_included": False,
        "GPU_calls": 0,
    }))


if __name__ == "__main__":
    main()
