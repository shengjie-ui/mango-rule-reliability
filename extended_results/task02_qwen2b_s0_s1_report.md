# Task 02: Qwen3.5-2B Format Supervision Boundary Ablation (S0 vs S1, lr=2e-4)

- **Pairs**: `1260` exact pairs (126 items × 2 train seeds `(102, 2026)` × 5 gen seeds)

| Scoring Rule / Metric | S0 (%) | S1 (%) | S1 − S0 (pp) | 95% Cluster CI (pp) | 99% Cluster CI (pp) |
|---|---:|---:|---:|---|---|
| Frozen Strict Parseable | 18.97 | 13.02 | **-5.95** | [-10.86, -1.74] | [-12.40, -0.63] |
| Frozen Strict Accuracy | 11.27 | 6.03 | **-5.24** | [-9.06, -2.00] | [-10.38, -1.25] |
| Post-hoc Single-Newline Parseable | 23.17 | 14.44 | **-8.73** | [-13.39, -4.64] | [-14.91, -3.56] |
| Post-hoc Single-Newline Accuracy | 14.05 | 7.14 | **-6.90** | [-10.42, -3.88] | [-11.51, -3.05] |
| Post-hoc Relaxed Last-Tag Parseable | 24.60 | 19.92 | **-4.68** | [-9.35, -0.31] | [-10.70, +1.07] |
| Post-hoc Relaxed Last-Tag Accuracy | 15.08 | 10.71 | **-4.37** | [-7.61, -1.72] | [-8.67, -0.89] |

## Output Bucket Counts
- **S0**: `{'PARSED': 239, 'OTHER': 622, 'U1_missing_ans': 309, 'U2_inline_multi_tag': 3, 'U2_inline_single_tag': 87}`
- **S1**: `{'PARSED': 164, 'OTHER': 1057, 'U1_missing_ans': 7, 'U2_inline_single_tag': 30, 'U2_inline_multi_tag': 2}`
- **Strict Correct 2×2**: `{'S0=True_S1=True': 56, 'S0=False_S1=False': 1098, 'S0=True_S1=False': 86, 'S0=False_S1=True': 20}`