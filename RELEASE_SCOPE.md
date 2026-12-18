# Release scope (v4.1.0, public)

This release is the public, MIT-licensed reproducibility archive accompanying the diagnostic evaluation *Decoupling Format Compliance from Rule-Judgment Reliability under Domain QLoRA Fine-Tuning*. Every file in this repository is publicly released under the terms in `LICENSE`.

## What this release includes

- **172,440 anonymized formal scored records**: 54,000 for the primary `Qwen3.5-4B` study (`data/formal_scored_records.jsonl`), 113,400 for the three extension families `Qwen3.5-2B`, `MiniCPM3-4B` and `Phi-3.5-mini` (`data/multifamily_formal_scored_records.jsonl.gz`), and **5,040 for the controlled supervision-boundary ablation** (`S0` vs `S1`, `Qwen3.5-4B`, `lr=2e-4`, training seeds 102/2026, original stage; `data/format_ablation_scored_records.jsonl`).
- **240 text-redacted primary AI blind-audit labels** (`data/stage1_AI_annotation_labels.jsonl`) and **600 anonymized independent human blind-review labels** from four raters `R1–R4` (`data/stage1_human_review_4raters_labels.jsonl`).
- **184 Stage-2 development scored records** (`data/stage2_development_scored_records.jsonl`).
- Sampling design, inclusion weights and the exact estimator for **61 weighted domains** (`weighted_audit/`), the frozen strict parser and synthetic demo suite (`minimal_cpu_v0_2/`), the four-track structural item validator (`schema_tools/`), and the deterministic pure-CPU verification suite (`run_all.py` and its replay scripts).

## What this release excludes

Copyrighted third-party Chinese agricultural standard PDFs, raw standard clauses, verbatim prompts, free-form generated texts, token sequences, LoRA adapter weights, and the private identifier mapping (`PRIVATE_record_mapping_NOT_FOR_RELEASE.json`) are **not** distributed. Public Chinese national and local standards remain available through their official channels (`openstd.samr.gov.cn`, `dbba.sacinfo.org.cn`).

## Honest reproduction boundary

`python -B run_all.py` deterministically reproduces every table count, paired accuracy/parseability trajectory, controlled-seed paired contrast, 61-domain weighted failure estimate, 4-rater Fleiss' κ / pairwise Cohen's κ values, and the `S0` vs `S1` format-ablation endpoints reported in the README. It does **not** re-run GPU training or inference, does **not** re-parse withheld model output text, and does **not** substitute for external human annotation. The 240 primary labels remain an AI-authored self-audit; the 600 human labels are the independent human reference.

The format loss-mask ablation (`S0` vs `S1`, 5,040 runs, `Qwen3.5-4B`, `lr=2e-4`) is included since v4.1.0. Its pre-specified **primary endpoint** is the frozen strict parser: parseable 28.02% → 12.22% and strict accuracy 25.91% → 11.27% (`S1 − S0` −15.79 pp parseable, 95% clustered-bootstrap CI [−18.45, −13.07]; −14.64 pp strict, 95% CI [−17.03, −12.39]). Two further scoring views are **post-hoc diagnostics**, reported separately and not part of the primary endpoint: single-newline repair (29.25% → 65.12%) and relaxed last-tag normalization (29.25% → 67.98%). Because neither arm supervises the preceding newline, the ablation demonstrates sensitivity of output formatting and downstream strict scoring to supervision boundaries, not a complete causal explanation or preserved reasoning on shifted parseable subsets.

The local reference environment is Python 3.12 with NumPy 2.3.5; the replay dependency is declared as `numpy>=1.24` for portability.
