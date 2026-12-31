# Extended Results Archive (v4.8.0)

To keep the main manuscript concise and focused (*Agriculture*, MDPI), detailed auxiliary tables, supplementary control breakdowns, exploratory diagnostics, and retired figures are permanently archived here under Zenodo Concept DOI [`10.5281/zenodo.25553920`](https://doi.org/10.5281/zenodo.25553920) rather than submitted as a separate Supplementary Materials Word document.

## Reviewer Navigation Index

| Resource | Location in Repository | Contents |
|---|---|---|
| **Task #01 Answer-Only Alignment Control** (10,584 runs) | [`task01_answer_only_report.md`](task01_answer_only_report.md), [`task01_answer_only_summary.json`](task01_answer_only_summary.json) | `Qwen3.5-4B` & `Qwen3.5-2B` across `chat_answer_only` and `raw_train_template` with 15-cluster 95%/99% CIs |
| **Task #02 Cross-Scale S0/S1 Replication** (1,260 pairs) | [`task02_qwen2b_s0_s1_report.md`](task02_qwen2b_s0_s1_report.md), [`task02_qwen2b_s0_s1_summary.json`](task02_qwen2b_s0_s1_summary.json) | `Qwen3.5-2B` (lr = 2e-4, seeds 102 & 2026) strict + post-hoc CIs, bucket counts, and exact paired transition matrix |
| **Task #03 Greedy (T=0), Edge Latency, Format Decoupling & Chat-Template SFT** (2,520 runs) | [`task03_v30_greedy_decoupling_chat_report.md`](task03_v30_greedy_decoupling_chat_report.md), [`task03_v30_greedy_decoupling_chat_summary.json`](task03_v30_greedy_decoupling_chat_summary.json) | `T=0` greedy checks, 8 GB RTX 4060 VRAM/latency, two-step constrained option selection (100% parseable), cross-family `MiniCPM3-4B` answer-only, and native chat-template SFT (`Qwen3.5-4B` `1e-5` & `Qwen3.5-2B` `2e-4`) |
| **Task #04 Closed-Book, Positive Control (TA-184) & Early-Stopping Ladder** (1,890 formal + 432 dev runs) | [`task04_v31_positive_chat_closedbook_summary.json`](task04_v31_positive_chat_closedbook_summary.json), [`task04_v31_formal_agronomy_and_G15_stats.json`](task04_v31_formal_agronomy_and_G15_stats.json) | Closed-book controls, 3-model zero-overlap task- & format-aligned positive control (`TA-184`), Epoch 1–3 early stopping, 4B/2B native chat-template `A_700` `2e-4`, and `G=15` BCa/cluster-*t*/Wilcoxon stats |
| **Task #05 2-Shot Baseline, 2-Seed Early-Stop Parity, Clean VRAM & 7-Operation Reclassification** (1,134 formal + 72 dev runs) | [`task05_v32_2shot_seedparity_vram_ops_summary.json`](task05_v32_2shot_seedparity_vram_ops_summary.json) | 2-shot few-shot baseline (`TA-1505-01_A/B`), `Qwen3.5-2B` `seed102` Ep 1–3 early stopping, clean isolated-process VRAM, 7 clause-level operations, Table 7 `G=15` 95% CIs & saturation TOST |
| **Task #06 2-Seed TA-184 Positive-Control Parity & S2 Full-Delimiter Unmasking** (630 formal + 216 dev runs) | [`task06_v33_ta184_seed2026_and_s2_unmasked_summary.json`](task06_v33_ta184_seed2026_and_s2_unmasked_summary.json) | `TA-184` second seed (`seed2026`, Ep 1–3 early stop + formal-126 across 3 models), input-identical `S2` (`\n答案：` all 3 tokens unmasked) on 4B & 2B, paired `TA-184 - 2-shot` CIs/p-values, Stage 1–2 `L3` consistency audit |
| **Task #07 Complete 3-Model x 2-Seed Step-2 Chat-Template Symmetry** (2,016 formal + 216 dev runs) | [`task07_v34_step2_chat_symmetry_summary.json`](task07_v34_step2_chat_symmetry_summary.json) | Native `chat_template` `A_700` + `dev-24` early stopping on `MiniCPM3-4B` (`s102`, `s2026`) & `Qwen3.5-4B` (`s2026`), completing full `3 models x 2 seeds` symmetry across all 12 fine-tuned trajectories (`936` dev runs) |
| **Extended Tables & Exploratory Diagnostics** | [`extended_tables_and_diagnostics.md`](extended_tables_and_diagnostics.md) | 19-standard breakdown, dev-set P1–P6 error modes, 4B/2B S0–S1 transition matrices, external premise probes, and dev calibration scorecard |
| **126-Item Redacted Metadata Index** | [`../metadata/benchmark_126_redacted_index.csv`](../metadata/benchmark_126_redacted_index.csv) | All 126 formal items with standard ID, clause, exact PDF page, topic, tier, and polarity |
| **A_700 27-Source Inventory & QC Protocol** | [`../metadata/A700_27_sources_and_protocol.md`](../metadata/A700_27_sources_and_protocol.md) | Complete 27-document classification table and anti-contamination protocol |
| **49:7-to-30:26 Polarity Sensitivity Audit** | [`../metadata/polarity_49_7_sensitivity.md`](../metadata/polarity_49_7_sensitivity.md) | Exact reconstruction verifying 12/12 direction and significance invariance |
| **Model SHA-256 Fingerprints, Hardware & AI Ledger** | [`../metadata/models_hardware_ai_disclosure.md`](../metadata/models_hardware_ai_disclosure.md) | Model IDs, licenses, hardware specs, and MDPI generative AI disclosure |
| **Exact Prompt Templates & 5 Illustrative Items** | [`../prompts/prompt_templates.md`](../prompts/prompt_templates.md), [`../examples/sample_items_5.json`](../examples/sample_items_5.json) | Exact zero-shot and alignment prompts + 5 curated sample items |
| **Retired / Extended High-Resolution Figures** | [`figures/`](figures/) | `Fig1_architecture.png`, `Fig2_benchmark_training.png`, `Fig6_human_blind_review.png`, `FigS1_variants_matrix.png`, `FigS2_robustness_seeds.png`, `FigS3_premise_probes.png`, `FigS4_dev_calibration.png` |

## Per-Run De-Identified Scored Logs (Zero Copyrighted Text)

- [`task01_answer_only_scored.jsonl.gz`](task01_answer_only_scored.jsonl.gz): all **10,584** scored per-run records for Task #01 (raw model/standard text stripped).
- [`task02_qwen2b_s0_s1_scored.jsonl.gz`](task02_qwen2b_s0_s1_scored.jsonl.gz): all **2,520** scored per-run records (1,260 exact pairs) for Task #02 (raw model/standard text stripped).
- [`replay_task01_task02.py`](replay_task01_task02.py): offline CPU verifier (`python -B extended_results/replay_task01_task02.py`) reproducing all Task #01 and Task #02 summary points from the gzipped logs.
- [`task03_v30_greedy_decoupling_chat_scored.jsonl.gz`](task03_v30_greedy_decoupling_chat_scored.jsonl.gz): all **2,520** scored per-run records for Task #03 (raw text stripped).
- [`replay_task03_v30.py`](replay_task03_v30.py): offline CPU verifier (`python -B extended_results/replay_task03_v30.py`) reproducing all Task #03 summary points.
- [`task04_v31_positive_chat_closedbook_scored.jsonl.gz`](task04_v31_positive_chat_closedbook_scored.jsonl.gz): all **2,322** de-identified scored rows for Task #04 (`1,890` formal + `432` isolated-dev).
- [`replay_task04_v31.py`](replay_task04_v31.py): offline CPU verifier (`python -B extended_results/replay_task04_v31.py`).
- [`task05_v32_2shot_seedparity_vram_ops_scored.jsonl.gz`](task05_v32_2shot_seedparity_vram_ops_scored.jsonl.gz): all **1,206** de-identified scored rows for Task #05 (`1,134` formal + `72` isolated-dev).
- [`replay_task05_v32.py`](replay_task05_v32.py): offline CPU verifier (`python -B extended_results/replay_task05_v32.py`).
- [`task06_v33_ta184_seed2026_and_s2_unmasked_scored.jsonl.gz`](task06_v33_ta184_seed2026_and_s2_unmasked_scored.jsonl.gz): all **846** de-identified scored rows for Task #06 (`630` formal + `216` isolated-dev).
- [`replay_task06_v33.py`](replay_task06_v33.py): offline CPU verifier (`python -B extended_results/replay_task06_v33.py`).
- [`task07_v34_step2_chat_symmetry_scored.jsonl.gz`](task07_v34_step2_chat_symmetry_scored.jsonl.gz): all **2,232** de-identified scored rows for Task #07 (`2,016` formal + `216` isolated-dev).
- [`replay_task07_v34.py`](replay_task07_v34.py): offline CPU verifier (`python -B extended_results/replay_task07_v34.py`).
