# Reproduction commands

1. Install Python 3.10+ (local reference environment: Python 3.12 with NumPy 2.3.5) and run `python -m pip install -r requirements-replay.txt`.
2. Run `python -B run_all.py` from any directory. All shipped checks must exit 0.
3. Consult `expected_numeric_points.json`, `expected_multifamily_points.json` and `expected_format_ablation_points.json` for the real scored-record point estimates. The scripts reconstruct them from the JSONL rows before comparing; they do not simply print the expected files.

The entry point invokes:

- `verify_archive.py`: root SHA-256 lock, row counts (54,000 primary + 113,400 multi-family + 5,040 format ablation + 240 AI labels + 600 human labels + 184 Stage-2 development), and 61-domain weighted replay.
- `minimal_cpu_v0_2/replay.py`: actual frozen parser/statistics functions on 24 synthetic records, including 11 parser self-checks.
- `numeric_replay.py`: exact record/schema checks, 50 formal count groups, 12 development condition groups, controlled paired point estimates and separate primary/secondary Stage-2 LOSO ranges.
- `multifamily_replay.py`: all 113,400 cross-family/cross-scale records, exact paired point estimates and selection-bias verification.
- `format_ablation_replay.py`: all 5,040 `S0`/`S1` supervision-boundary ablation records (primary strict parseability/accuracy, both post-hoc diagnostics, `U1`/`U2` counts) and the exact paired `S1 − S0` two-seed item-mean differences.
- `human_review_replay.py`: 4-rater Fleiss' κ (`0.8385` fine / `0.8859` coarse), pairwise Cohen's κ versus the primary AI labels, and weighted `R1` sensitivity on the core unparsed domain.

Bootstrap confidence intervals attached to earlier scientific summaries are not recreated by the real-record replay. The synthetic demo exercises the frozen cluster-bootstrap implementation using fictional data. LOSO is a sensitivity analysis, not a confidence interval. Training/inference software versions are distinct from this small CPU replay environment.

`.gitattributes` deliberately uses `-text`: automatic newline conversion would invalidate the byte-for-byte manifests. Do not normalize historic code or data files before verification. New release documentation uses UTF-8. No scripts need an API key, model download or GPU. The source validator is a structural tool; passing it is not expert agronomic validation.
