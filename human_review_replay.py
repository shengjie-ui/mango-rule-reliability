"""Pure-CPU verification of 4-rater independent human blind review (600 annotations: R1=240, R2/R3/R4=120)."""
from collections import Counter, defaultdict
from pathlib import Path
import json


def cohen_kappa(y1, y2):
    n = len(y1)
    po = sum(a == b for a, b in zip(y1, y2)) / n
    c1, c2 = Counter(y1), Counter(y2)
    pe = sum((c1[k] / n) * (c2[k] / n) for k in (set(c1) | set(c2)))
    return po, (po - pe) / (1.0 - pe) if pe < 1.0 else 1.0


def fleiss_kappa(matrix):
    N, k = len(matrix), len(matrix[0])
    cats = sorted({c for row in matrix for c in row})
    idx = {c: i for i, c in enumerate(cats)}
    counts = [[0] * len(cats) for _ in range(N)]
    for i, row in enumerate(matrix):
        for c in row:
            counts[i][idx[c]] += 1
    pj = [sum(counts[i][j] for i in range(N)) / (N * k) for j in range(len(cats))]
    Pi = [(sum(nij * nij for nij in counts[i]) - k) / (k * (k - 1)) for i in range(N)]
    Pbar = sum(Pi) / N
    Pe = sum(p * p for p in pj)
    return (Pbar - Pe) / (1.0 - Pe) if Pe < 1.0 else 1.0


def main() -> int:
    root = Path(__file__).resolve().parent
    ai = {}
    with (root / "data/stage1_AI_annotation_labels.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                lbl = d["annotation"]["primary_label"]
                ai[d["blind_id"]] = (lbl, "L2_L3" if lbl in ("L2", "L3") else lbl)

    by_r = defaultdict(dict)
    n_rows = 0
    with (root / "data/stage1_human_review_4raters_labels.jsonl").open("r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                d = json.loads(line)
                by_r[d["rater_id"]][d["blind_id"]] = d
                n_rows += 1
    assert n_rows == 600, n_rows
    assert len(by_r["R1"]) == 240 and all(len(by_r[r]) == 120 for r in ("R2", "R3", "R4"))

    shared = sorted(set(by_r["R1"]) & set(by_r["R2"]) & set(by_r["R3"]) & set(by_r["R4"]))
    assert len(shared) == 120
    fk_fine = fleiss_kappa([[by_r[r][b]["primary_label"] for r in ("R1", "R2", "R3", "R4")] for b in shared])
    fk_coarse = fleiss_kappa([[by_r[r][b]["coarse_label"] for r in ("R1", "R2", "R3", "R4")] for b in shared])
    assert abs(fk_fine - 0.8385) < 0.0005, fk_fine
    assert abs(fk_coarse - 0.8859) < 0.0005, fk_coarse

    vs_ai = {}
    for r in ("R1", "R2", "R3", "R4"):
        ids = sorted(by_r[r])
        po_f, kp_f = cohen_kappa([by_r[r][b]["primary_label"] for b in ids], [ai[b][0] for b in ids])
        po_c, kp_c = cohen_kappa([by_r[r][b]["coarse_label"] for b in ids], [ai[b][1] for b in ids])
        vs_ai[r] = {"n": len(ids), "fine_agree": round(po_f * 100, 2), "fine_kappa": round(kp_f, 4), "coarse_agree": round(po_c * 100, 2), "coarse_kappa": round(kp_c, 4)}

    design = json.loads((root / "weighted_audit/sampling_design.json").read_text(encoding="utf-8"))
    weights = {x["blind_id"]: float(x["weight"]) for x in design["mapping"]}
    core32 = [x["blind_id"] for x in design["mapping"] if "/lr2e4/ordinary/unparsed" in x["stratum_id"]]
    tw = sum(weights[b] for b in core32)
    r1_w = Counter()
    for b in core32:
        r1_w[by_r["R1"][b]["coarse_label"]] += weights[b]
    r1_core32 = {k: round(v / tw * 100, 2) for k, v in sorted(r1_w.items())}
    assert abs(r1_core32["L1"] - 78.20) < 0.02, r1_core32

    print(json.dumps({
        "human_review_rows_verified": n_rows,
        "shared_4rater_n": len(shared),
        "fleiss_kappa_fine": round(fk_fine, 4),
        "fleiss_kappa_coarse": round(fk_coarse, 4),
        "vs_ai": vs_ai,
        "R1_core32_weighted_pct": r1_core32,
        "passed": True,
    }))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
