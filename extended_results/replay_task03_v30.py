"""Offline pure-CPU verifier reproducing all Task #03 (v4.4.0) deterministic T=0, decoupling,
cross-family MiniCPM3 answer-only, and native chat-template SFT control summary points."""
import gzip
import json
from pathlib import Path

EXT = Path(__file__).resolve().parent


def main():
    summary = json.loads((EXT / "task03_v30_greedy_decoupling_chat_summary.json").read_text("utf-8"))
    with gzip.open(EXT / "task03_v30_greedy_decoupling_chat_scored.jsonl.gz", "rt", encoding="utf-8") as fh:
        rows = [json.loads(ln) for ln in fh if ln.strip()]
    assert len(rows) == summary["total_runs"], (len(rows), summary["total_runs"])

    for jk, meta in summary["jobs"].items():
        sub = [r for r in rows if r["job_key"] == jk]
        assert len(sub) == 126, (jk, len(sub))
        sp = round(sum(bool(r["strict_parseable"]) for r in sub) / 126 * 100, 2)
        sa = round(sum(bool(r["strict_correct"]) for r in sub) / 126 * 100, 2)
        assert abs(sp - meta["strict_parse_pct"]) <= 0.01, (jk, sp, meta["strict_parse_pct"])
        assert abs(sa - meta["strict_acc_pct"]) <= 0.01, (jk, sa, meta["strict_acc_pct"])
        if meta.get("decoupled_acc_pct") is not None:
            da = round(sum(bool(r["decoupled_correct"]) for r in sub) / 126 * 100, 2)
            assert abs(da - meta["decoupled_acc_pct"]) <= 0.01, (jk, da, meta["decoupled_acc_pct"])

    print(json.dumps({
        "passed": True,
        "task03_verified_jobs": len(summary["jobs"]),
        "task03_verified_rows": len(rows),
        "raw_text_included": False,
        "GPU_calls": 0,
    }))


if __name__ == "__main__":
    main()
