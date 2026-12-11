# Reproduction commands

1. Install Python3.12 and `python -m pip install -r requirements-replay.txt`.
2. Run `python -B run_all.py` from any directory. All shipped checks must exit0.
3. Consult `expected_numeric_points.json` for real scored-record point estimates. The script reconstructs them from the JSONL rows before comparing; it does not simply print the expected file.

The entry point invokes:

- `verify_archive.py`: root SHA-256 lock, row counts and61-domain weighted replay.
- `minimal_cpu_v0_2/replay.py`: actual frozen parser/statistics functions on24 synthetic records, including11 parser self-checks.
- `numeric_replay.py`: exact record/schema checks,50 formal count groups,12 development condition groups, controlled paired point estimates and separate primary/secondary Stage-2 LOSO ranges.

Bootstrap confidence intervals attached to earlier scientific summaries are not recreated by the real-record replay. The synthetic demo exercises the frozen cluster-bootstrap implementation using fictional data. LOSO is a sensitivity analysis, not a confidence interval. Training/inference software versions are distinct from this small CPU replay environment.

`.gitattributes` deliberately uses `-text`: automatic newline conversion would invalidate the byte-for-byte manifests. Do not normalize historic code or data files before verification. New release documentation usesUTF-8. No scripts need an API key, model download or GPU. The source validator is a structural tool; passing it is not expert agronomic validation.
