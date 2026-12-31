# Released data and exclusions

The released JSONL files contain stable anonymous record, item and source-cluster IDs, model/family/phase/condition labels, generation seeds, finish reasons, parse states, answer/gold/target option indices, strict scores, human-review labels, and provenance hashes. Raw source/generation text and identifying local paths are excluded. Source-file hashes enable local provenance matching; the private mapping is not shipped.

The formal cohort has **172,440** records: 54,000 primary `Qwen3.5-4B` runs (`data/formal_scored_records.jsonl`), 113,400 runs across `Qwen3.5-2B`, `MiniCPM3-4B` and `Phi-3.5-mini` (`data/multifamily_formal_scored_records.jsonl.gz`, gzip-compressed to keep every single file well below GitHub's 50 MB limit), and 5,040 format-ablation runs (`data/format_ablation_scored_records.jsonl`; `S0` vs `S1`, `Qwen3.5-4B`, `lr=2e-4`, training seeds 102/2026, original stage). The 240 primary AI-audit label rows overlap the controlled formal output population; they are not new model runs. The 600 independent human blind-review annotations (`R1`: 240 items; `R2–R4`: shared 120-item subset) are anonymized labels from the same stratified pool. The 184 Stage-2 records are development data, not independent confirmation.

The format-ablation file has 5,040 rows (2,520 per arm). Each row carries the arm (`S0`/`S1`), training seed, item ID, the primary strict parse/accuracy fields, the two post-hoc diagnostic fields, and the unparsed-bucket label; `expected_format_ablation_points.json` holds the exact expected aggregates and paired two-seed item-mean differences verified by `format_ablation_replay.py`.

The weighted audit includes sampling strata, selection probabilities, inclusion weights, the stateless estimator and exact expected domain estimates. Quote/evidence text is withheld. Scores and labels can be numerically replayed, but their semantic judgments cannot be independently verified from these derivatives alone.

No third-party standard PDFs or model weights are distributed. The MIT code/data license covers only original material present in this repository, not excluded copyrighted standards. Any downstream use must respect the rights attached to independently obtained source materials.

---

## Additions in `v4.2.0` (MDPI *Agriculture* Revision Transparency Upgrade)

- `prompts/prompt_templates.{md,json}`: Exact verbatim two-part evaluation prompt, QLoRA training template (`S0` vs. `S1` 2-token loss-mask boundary), zero-retraining answer-only control prompts, and `enable_thinking=False` rendering rules.
- `metadata/benchmark_126_redacted_index.{csv,jsonl}`: Complete `126`-item redacted index (`I0001–I0126`, `S001–S015`, Tier A/B, standard code, clause reference, page reference, agronomy domain, option count, pre-eval polarity-swap flag) with zero copyrighted full text or local paths.
- `examples/sample_items_5.json`: Five curated representative manuscript items (`CAND-CH-04`, `CAND-CJ-02`, `CAND-CJ3-03`, `CAND-TH3-01`, `CAND-CA-01`) illustrating the exact closed-set schema.
- `metadata/A700_27_sources_and_protocol.{md,csv,json}`: Complete 27-source classification inventory and construction/QC protocol for `A_700` (without redistributing raw QA texts or PDFs).
- `metadata/polarity_49_7_sensitivity.{md,json}`: Pre-evaluation `49:7 → 30:26` 1-to-1 stem-swap provenance and exact zero-approximation `49:7` sensitivity reconstruction across all 4 models × 3 learning rates (`12/12` direction & significance invariant).
- `metadata/models_hardware_ai_disclosure.{md,json}`: Exact HuggingFace repo IDs, licenses, `config.json`/`tokenizer.json` SHA-256 prefixes, hardware/software stack, and MDPI Generative AI disclosure ledger.
- `DUA_COPYRIGHT_ACCESS.md`: Formal copyright-compliant academic verification request policy (DUA).

---

## Additions in `v4.4.0` (Deterministic Greedy, Format Decoupling & Native Chat-Template Controls)

- `extended_results/task03_v30_greedy_decoupling_chat_scored.jsonl.gz`: De-identified per-run records for all **2,520** deterministic `T = 0` runs on an 8 GB RTX 4060 GPU (total study archive: **188,064** controlled runs = `172,440` primary + `10,584` answer-only + `2,520` 2B S0/S1 + `2,520` v3.0 greedy/decoupling/chat-template controls).
- `extended_results/task03_v30_greedy_decoupling_chat_summary.json`, `task03_v30_greedy_decoupling_chat_report.md`, and `replay_task03_v30.py`: Full numerical summary, native chat-template `Qwen3.5-2B` (`lr=2e-4`) training receipt metadata, and offline pure-CPU verifier.
- `assets/fig0_graphical_abstract.png` & `extended_results/figures/Fig5_s0_s1_cross_scale_v30.png`: Updated `v3.0` Graphical Abstract and 4-panel cross-scale (`4B` vs. `2B`) S0/S1 figure.

---

## Additions in `v4.5.0` (4-Step Controlled Intervention Ladder: Positive Control, Early Stopping & Closed-Book Controls)

- `extended_results/task04_v31_positive_chat_closedbook_scored.jsonl.gz`: De-identified per-run records for **2,322** additional RTX 4060 deterministic `T = 0` runs (`1,890` formal 126-item runs + `432` 24-item isolated-dev early-stopping runs; cumulative formal/control archive: **189,954** runs).
- `extended_results/task04_v31_positive_chat_closedbook_summary.json` & `replay_task04_v31.py`: Complete summary metrics, zero-overlap `TA-184` (9 external standards) & `dev-24` (5 held-out standards) provenance manifest, Epoch 1–3 early-stopping trajectories, and offline CPU verifier.
- `extended_results/task04_v31_formal_agronomy_and_G15_stats.json`: Full 126-item locked formal parseable agronomic error census (`4,450 / 21,288 = 20.90%`) and finite-cluster `G = 15` BCa, Cluster-*t*, Wilcoxon, and non-superiority/TOST tables.
- Updated `assets/fig0_graphical_abstract.png` (`v3.1`), `extended_results/figures/Fig1_architecture_v31.png`, and `extended_results/figures/FigS1_benchmark_training_v31.png`.

---

## Additions in `v4.6.0` (2-Shot Few-Shot Baseline, 2-Seed Early-Stopping Parity, Isolated VRAM & 7-Operation Reclassification)

- `extended_results/task05_v32_2shot_seedparity_vram_ops_scored.jsonl.gz` & `task05_v32_2shot_seedparity_vram_ops_summary.json`: De-identified per-run records for **1,206** additional RTX 4060 deterministic `T = 0` runs (`1,134` formal 126-item runs + `72` 24-item isolated-dev runs; cumulative archive: **191,088** formal/control runs + **504** isolated-dev early-stopping runs), plus isolated-subprocess peak allocated VRAM profiles, Table 7 `G = 15` cluster 95% CIs & saturation TOST equivalence, and cross-corpus `A_700` 4-gram Jaccard bounds (`max = 0.1902`).
- `metadata/benchmark_126_agronomic_operations.csv`: Complete clause-level reclassification of all `N = 126` formal items (`I0001–I0126`) across the seven actual mango agronomic operations (`28, 25, 19, 16, 15, 15, 8`).
- `extended_results/replay_task05_v32.py`: Offline pure-CPU verifier (`python -B extended_results/replay_task05_v32.py`).
- Updated `assets/fig0_graphical_abstract.png` (`v3.2`) and `extended_results/figures/Fig{1,4,S1,S2}_*_v32.png`.

---

## Additions in `v4.7.0` (2-Seed `TA-184` Positive Control, `S2` Full-Delimiter Unmasking, Stage 1–2 Consistency & Standard Validity Audit)

- `extended_results/task06_v33_ta184_seed2026_and_s2_unmasked_scored.jsonl.gz` & `task06_v33_ta184_seed2026_and_s2_unmasked_summary.json`: De-identified per-run records for **846** additional RTX 4060 deterministic `T = 0` runs (`630` formal 126-item runs + `216` 24-item isolated-dev runs; cumulative archive: **191,718** formal/control runs + **720** isolated-dev early-stopping runs across all 9 fine-tuned trajectories + 3 Base), paired `G = 15` `2-seed TA-184 vs. 2-shot` significance tests, Stage 1–2 `L3` verdict consistency audit, weighted Hoeffding (1963, Theorem 2) proof metadata, and official Dec-2026 standard validity status.
- `extended_results/replay_task06_v33.py`: Offline pure-CPU verifier (`python -B extended_results/replay_task06_v33.py`).
- Updated `metadata/benchmark_126_agronomic_operations.csv` (adding Dec-2026 validity status and `OP4` commercial orchard IPM vs. `GB/T 17980.98` trial sub-roles), `assets/fig0_graphical_abstract.png` (`v3.3`), and `extended_results/figures/Fig{1,4,S1,S2}_*_v33.png`.

---

## Additions in `v4.8.0` (Complete `3-Model × 2-Seed` Step-2 Native Chat-Template Symmetry Suite)

- `extended_results/task07_v34_step2_chat_symmetry_scored.jsonl.gz` & `task07_v34_step2_chat_symmetry_summary.json`: De-identified per-run records for **2,232** additional RTX 4060 deterministic `T = 0` runs (`2,016` formal 126-item runs + `216` 24-item isolated-dev runs; cumulative archive: **193,734** formal/control runs + **936** isolated-dev early-stopping runs across all 12 fine-tuned trajectories + 3 Base), completing symmetric two-seed `{102, 2026}` native `chat_template` `A_700` early-stopping evaluation across `Qwen3.5-4B`, `Qwen3.5-2B`, and `MiniCPM3-4B`.
- `extended_results/replay_task07_v34.py`: Offline pure-CPU verifier (`python -B extended_results/replay_task07_v34.py`).
- Updated `assets/fig0_graphical_abstract.png` (`v3.4`) and `extended_results/figures/Fig{1,4,S1,S2}_*_v34.png`.
