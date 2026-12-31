<div align="center">

# 🥭 Mango Rule Reliability (`mango-rule-reliability`)

**Decoupling Format Compliance from Rule-Judgment Reliability under Domain QLoRA Fine-Tuning**  
*A Paired Diagnostic Evaluation Benchmark on Chinese Mango Agronomy Standards*

[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](requirements-replay.txt)
[![Formal Runs](https://img.shields.io/badge/Formal%20Runs-193%2C734-orange.svg)](#key-findings)
[![Human Blind Review](https://img.shields.io/badge/Human%20Review-600%20Annotations%20(%CE%BA%3D0.84)-purple.svg)](#human-blind-review-reliability)
[![Replay](https://img.shields.io/badge/CPU%20Replay-Zero%20GPU%20Required-brightgreen.svg)](#quick-start-zero-gpu-replay)

[English](README.md) | [简体中文](README_zh.md) | [Release Scope & Privacy](RELEASE_SCOPE.md) | [Prompt Templates](prompts/prompt_templates.md) | [126-Item Index](metadata/benchmark_126_redacted_index.csv) | [DUA & Copyright](DUA_COPYRIGHT_ACCESS.md)

</div>

---

<p align="center">
  <img src="assets/fig0_graphical_abstract.png" width="92%" alt="Graphical Abstract: Five-stage diagnostic evaluation across 4 edge LLMs (172,440 formal runs)"/>
</p>

## Overview

In structured agricultural QA systems deployed on **8 GB consumer GPUs**, downstream software reads a closed label from the final line of an LLM response. Under aggressive 4-bit QLoRA fine-tuning on single-paragraph agronomy QA data, models often derive the right rule judgment in the body text yet fail strict grading simply by omitting the trailing `Answer:` line.

This repository provides the **text-redacted scored derivatives, anonymized multi-rater human blind-review labels, sampling weights, and deterministic pure-CPU verification suite** supporting our evaluation across **19 public Chinese mango agronomy standards**, **126 locked non-overlapping confirmatory items (15 source documents)**, and **4 lightweight open-weight LLMs (172,440 formal runs; 35 model checkpoints)**.

> **No GPU or LLM API is required.** Every table count, paired accuracy/parseability trajectory, cluster-bootstrap contrast, 61-domain weighted failure estimate, and 4-rater Fleiss' κ can be reproduced locally in seconds via `python -B run_all.py`.

<p align="center">
  <img src="assets/fig1_architecture.png" width="92%" alt="Evaluation architecture and diagnostic pipeline"/>
</p>

---

## Key Findings

### 1. Cross-Model & Cross-Scale Dose Response (126 Locked Original Items)

| Edge Model (8 GB VRAM) | Peak Train VRAM | `Base` Strict / Parse (%) | `1e-5` Strict / Parse (%) | `5e-5` Strict / Parse (%) | `2e-4` Strict / Parse (%) | Same-12 Clean-Prefix Parse Recovery |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **`Qwen3.5-4B`** *(Primary, 54,000 runs)* | 6,106 MB | 93.33 / 98.17 | 92.94 / 98.06 | 83.89 / 89.72 | **22.58 / 24.56** | `2e-4`: **+49.17 pp** |
| **`Qwen3.5-2B`** *(Scale-down, 37,800 runs)* | 4,217 MB | 77.54 / 94.52 | 75.67 / 91.51 | **30.20 / 37.50** | **14.01 / 23.73** | `5e-5`: **+47.50 pp** |
| **`MiniCPM3-4B`** *(Cross-family, 37,800 runs)* | 3,537 MB | 66.43 / 95.56 | 65.87 / 95.24 | 66.31 / 93.97 | 56.59 / 87.46 | `2e-4`: +7.50 pp |
| **`Phi-3.5-mini`** *(Low-baseline endpoint, 37,800 runs)* | 3,132 MB | 22.70 / 34.92 | 22.10 / 31.03 | 5.04 / 6.43 | 2.98 / 3.97 | `5e-5`: +45.42 pp |

- **No conservative QLoRA gain even without ceiling effects**: `1e-5` shows zero reliable accuracy gain over `Base` on `Qwen3.5-4B` (`-0.40 pp`), `Qwen3.5-2B` (`-1.87 pp`), and `MiniCPM3-4B` (`-0.56 pp`).
- **Capacity-modulated format cliff**: `Qwen3.5-2B` shifts the pure format-omission cliff leftward from `2e-4` to `5e-5` (`1,031/1,575` unparsed are `U1` normal-`<eos>` missing answer line) before entering format + content degradation at `2e-4`.
- **Architectural boundary**: `MiniCPM3-4B` defaults to 9.5-token single-line bare labels (`1.3%` two-part structure) and therefore avoids an `<eos>` omission cliff (`U1` = only `20/2,520` at `2e-4`).
- **Selective-classification trap**: Reporting conditional accuracy on parseable outputs alone introduces positive easy-item selection bias (`+2.35 pp` on `Qwen3.5-4B` at `2e-4`; up to `+54.34 pp` on `Phi-3.5-mini` at `5e-5`).

<p align="center">
  <img src="assets/fig8_multifamily_generalization.png" width="92%" alt="Cross-family and cross-scale learning-rate dose response"/>
</p>

### 2. Controlled Supervision-Boundary Ablation (`S0` vs. `S1`, `Qwen3.5-4B`, `lr=2e-4`, 5,040 Runs)

Keeping all `700/700` tokenized input sequences identical and shifting only the two `答案：` tokens into loss supervision (`34,805 → 36,205` supervised tokens/epoch) alters output presentation and produces **opposite movements under strict vs. post-hoc scoring**:

| Scoring Definition (`N = 2,520` / arm) | `S0` (Masked `答案：`) | `S1` (Supervised `答案：`) | `S1 − S0` |
| :--- | :---: | :---: | :---: |
| **Primary: Frozen Strict Parser (Parseable / Correct)** | 28.02% / **25.91%** | 12.22% / **11.27%** | **−15.79 pp** / **−14.64 pp** (`[-17.03, -12.39]`) |
| *Post-hoc Diagnostic 1*: Insert single `\n` before last inline `答案：`, keep all frozen parser rules | 31.94% / 29.25% | 71.55% / **65.12%** | +39.60 pp / **+35.87 pp** (+1,357 recovered) |
| *Post-hoc Diagnostic 2*: Relaxed last inline `答案：` normalized unique match (incl. 72 duplicate-tag rows) | 31.94% / 29.25% | 74.40% / **67.98%** | +42.46 pp / **+38.73 pp** |

> `U1` missing-tag drops from `1,536 → 459`, while `U2` inline-tag rises from `213 → 1,706` (`1,624` single-tag + `82` multi-tag). Because neither arm supervises the preceding newline, this controlled ablation demonstrates sensitivity of output formatting and strict downstream scoring to supervision boundaries, without claiming newline supervision as an independently tested sole cause or preserved reasoning on shifted parseable subsets.

### 3. Human Blind Review Reliability (600 Independent Annotations)

Four independent human reviewers (`R1–R4`) audited the identity-blinded 240-sample stratified pool using a **zero-prefill** web interface (`R1`: all 240 items; `R2–R4`: shared 120-item stratified subset; 0% exact quote overlap with primary AI audit):

- **4-Rater Inter-Rater Reliability (`n = 120 × 4`)**: Fleiss' **κ = 0.8385** (fine labels `L0–L6`) and **κ = 0.8859** (functional grouping merging `L2/L3` content errors; 85.83% unanimous agreement).
- **Human vs. Primary Audit Agreement**: `R1` (`n = 240`) reaches **92.08% (κ = 0.8786)**; `R2–R4` (`n = 120` each) reach **87.50%–93.33% (κ = 0.8132–0.8993)**.
- **Weighted Core Domain Stability (`Qwen3.5-4B lr2e4 unparsed, N = 7,731, n = 32`)**: Primary audit estimates **78.04%** pure format failure (`L1`) and **15.65%** content error (`L2/L3`); full independent human audit (`R1`) yields **78.20%** `L1` (+ 3.07% synonym `L0`) and **12.42%** `L2/L3` (`L4` = 6.31% in both; `L5` explicit premise refutation = **0 / 600** across all human annotations).

---

## Quick Start (Zero-GPU Replay)

```bash
git clone https://github.com/shengjie-ui/mango-rule-reliability.git
cd mango-rule-reliability
pip install -r requirements-replay.txt
python -B run_all.py
```

### Verification Coverage (`run_all.py`)
1. `verify_archive.py` — Validates SHA-256 checksums in `MANIFEST.json`, row counts across all JSONL derivatives, and replays all **61 weighted Stage-1 domains** (`weighted_audit/replay_weights.py`).
2. `minimal_cpu_v0_2/replay.py` — Runs 11 parser unit self-checks and synthetic cluster-bootstrap sanity checks.
3. `numeric_replay.py` — Recomputes all 50 `Qwen3.5-4B` formal groups (`54,000` rows), controlled-seed paired contrasts, and Stage-2 LOSO diagnostic ranges (`184` rows).
4. `multifamily_replay.py` — Recomputes all `113,400` cross-family/cross-scale records (`Qwen3.5-2B`, `MiniCPM3-4B`, `Phi-3.5-mini`) and verifies exact paired point estimates & selection bias.
5. `human_review_replay.py` — Recomputes 4-rater Fleiss' κ (`0.8385 / 0.8859`), pairwise Cohen's κ, and `R1` weighted sensitivity on the `N = 7,731` core unparsed domain (`600` annotations).
6. `format_ablation_replay.py` — Verifies all `5,040` supervision-boundary ablation records (`S0` vs `S1`, `Qwen3.5-4B`, `lr=2e-4`): primary strict parseability/accuracy, both post-hoc diagnostics, `U1`/`U2` counts, and the exact paired `S1 − S0` two-seed item-mean differences.

---

## Repository Structure

```text
mango-rule-reliability/
├── README.md                                  # English documentation (this page)
├── README_zh.md                               # 简体中文项目主页说明
├── RELEASE_SCOPE.md                           # Explicit data scope, redaction & copyright boundaries
├── LICENSE                                    # MIT License
├── CITATION.cff                               # GitHub citation metadata
├── MANIFEST.json                              # Portable SHA-256 inventory of all archived files
├── REPRODUCIBILITY.md                         # Reproduction commands & environment notes
├── DATA_RELEASE.md                            # Released-field list & exclusions
├── requirements-replay.txt                    # Minimal pure-CPU dependency (NumPy)
├── run_all.py                                 # Unified single-command CPU verification entry
├── verify_archive.py                          # SHA-256, row-count & weighted-domain verifier
├── numeric_replay.py                          # Qwen3.5-4B (54,000) + Stage-2 (184) numeric verifier
├── multifamily_replay.py                      # 3-new-family (113,400) numeric verifier
├── human_review_replay.py                     # 4-rater human blind review (600) kappa & weight verifier
├── format_ablation_replay.py                  # S0/S1 supervision-boundary ablation (5,040) verifier
├── assets/                                    # Publication figures displayed in README
├── data/
│   ├── formal_scored_records.jsonl            # 54,000 anonymized Qwen3.5-4B formal records
│   ├── multifamily_formal_scored_records.jsonl.gz  # 113,400 anonymized 3-family formal records
│   ├── format_ablation_scored_records.jsonl   # 5,040 anonymized S0/S1 ablation records
│   ├── stage1_AI_annotation_labels.jsonl      # 240 primary blind-audit labels (text-redacted)
│   ├── stage1_human_review_4raters_labels.jsonl    # 600 anonymized 4-rater labels (R1–R4)
│   ├── stage2_development_scored_records.jsonl     # 184 Stage-2 development diagnostic records
│   └── training_supervision_audit.json        # Content-free A700 token supervision summary
├── weighted_audit/                            # Sampling design, weights & 61-domain estimator
├── minimal_cpu_v0_2/                          # Frozen strict parser & synthetic demo suite
└── schema_tools/                              # Four-track structural item validator
```

---

## Scope, Privacy & Data Availability

- **Included**: Text-redacted scored derivatives with stable anonymous IDs (`I0001–I0126`, `S001–S015`, `R1–R4`), SHA-256 provenance hashes, sampling weights, and deterministic pure-CPU verification scripts under the **MIT License**.
- **Excluded by design**: Copyrighted third-party Chinese agricultural standard PDFs, raw standard clauses, verbatim prompts, free-form generated texts, LoRA adapter weights, and private ID mappings. Public Chinese national and local standards can be accessed legally via `openstd.samr.gov.cn` and `dbba.sacinfo.org.cn`.

---

## Citation

If you use this diagnostic framework, parser, or scored benchmark derivatives, please cite:

```bibtex
@misc{mango_rule_reliability_2026,
  title  = {Decoupling Format Compliance from Rule-Judgment Reliability under Domain QLoRA Fine-Tuning: A Paired Diagnostic Evaluation on Chinese Mango Agronomy Standards},
  author = {shengjie-ui and contributors},
  year   = {2026},
  url    = {https://github.com/shengjie-ui/mango-rule-reliability},
  note   = {MIT License reproducibility archive (v4.2.0); author metadata to be updated upon journal publication}
}
```

A machine-readable record is also available in [`CITATION.cff`](CITATION.cff).

---

## What's New in `v4.2.0`

- **Exact Prompts & Loss-Mask Specs**: [`prompts/prompt_templates.md`](prompts/prompt_templates.md) & [`prompt_templates.json`](prompts/prompt_templates.json)
- **Redacted 126-Item Standard/Clause/Page Index**: [`metadata/benchmark_126_redacted_index.csv`](metadata/benchmark_126_redacted_index.csv) & `.jsonl` (zero copyrighted full texts)
- **5 Curated Illustrative Benchmark Items**: [`examples/sample_items_5.json`](examples/sample_items_5.json)
- **`A_700` 27-Source Inventory & QC Protocol**: [`metadata/A700_27_sources_and_protocol.csv`](metadata/A700_27_sources_and_protocol.csv)
- **`49:7 → 30:26` Polarity Sensitivity Reconstruction**: [`metadata/polarity_49_7_sensitivity.md`](metadata/polarity_49_7_sensitivity.md)
- **Model SHA-256 Fingerprints, Hardware & MDPI AI Disclosure**: [`metadata/models_hardware_ai_disclosure.md`](metadata/models_hardware_ai_disclosure.md)
- **Copyright-Compliant Academic Verification (DUA) & Zenodo Guide**: [`DUA_COPYRIGHT_ACCESS.md`](DUA_COPYRIGHT_ACCESS.md), [`ZENODO_RELEASE_GUIDE.md`](ZENODO_RELEASE_GUIDE.md)


## Extended Results (`extended_results/`)

Starting in **v4.3.0**, all extended tables, supplementary control summaries (`Task #01` answer-only alignment control, 10,584 runs; `Task #02` `Qwen3.5-2B` S0/S1 cross-scale replication, 1,260 exact pairs), exploratory premise-probe/calibration diagnostics, and retired figures are organized under [`extended_results/`](extended_results/README.md) in place of a standalone Supplementary Materials document (Zenodo Concept DOI: `10.5281/zenodo.25553920`).

---

## What's New in `v4.4.0`

- Added **`extended_results/task03_v30_greedy_decoupling_chat_*`** (2,520 deterministic `T = 0` runs on a single 8 GB RTX 4060; total archived runs: **188,064**): 8 GB VRAM/latency profiling, zero-retraining two-step constrained closed-set option selection (100% parseable; Qwen3.5-4B Base **96.83%**), cross-family `MiniCPM3-4B` `chat_answer_only`, and native chat-template SFT controls (`Qwen3.5-4B` `1e-5` & `Qwen3.5-2B` `2e-4`).
- Verify offline with `python -B extended_results/replay_task03_v30.py`.

---

## What's New in `v4.5.0`

- Added **`extended_results/task04_v31_*`** (1,890 formal + 432 isolated-dev `T = 0` runs on RTX 4060; cumulative formal/control archive: **189,954** runs): Closed-Book clause-withheld controls, 3-model Task- & Format-Aligned Positive Control (`TA-184`, 9 zero-overlap standards, Epoch 1–3 early stopping), 4B/2B native chat-template `A_700` `2e-4` controls, formal 126-item agronomic error census, and `G = 15` BCa/cluster-*t*/Wilcoxon robustness.
- Verify offline with `python -B extended_results/replay_task04_v31.py`.

---

## What's New in `v4.6.0`

- Added **`extended_results/task05_v32_*`** (1,134 formal + 72 isolated-dev `T = 0` runs; cumulative archive: **191,088** formal/control runs + **504** dev early-stopping runs): zero-training 2-shot baseline (`MiniCPM3-4B`, `Qwen3.5-2B`, `Qwen3.5-4B`), complete 2-seed `{102, 2026}` Epoch 1–3 early-stopping parity on `Qwen3.5-2B` `A_700` `chat_template`, isolated-subprocess peak VRAM profiles, 7-operation clause-level reclassification (`metadata/benchmark_126_agronomic_operations.csv`), Table 7 `G = 15` 95% CIs & saturation TOST, and `A_700` 4-gram Jaccard bounds.
- Verify offline with `python -B extended_results/replay_task05_v32.py`.

---

## What's New in `v4.7.0`

- Added **`extended_results/task06_v33_*`** (630 formal + 216 isolated-dev `T = 0` runs; cumulative archive: **191,718** formal/control runs + **720** dev early-stopping runs): complete two-seed `{102, 2026}` `TA-184` positive-control parity across `Qwen3.5-2B`, `MiniCPM3-4B`, and `Qwen3.5-4B`, input-identical `S2` full 3-token `\n答案：` unmasking ablation on `Qwen3.5-4B` and `Qwen3.5-2B`, paired `2-seed TA-184 vs. 2-shot` 15-cluster tests, Stage 1–2 `L3` consistency audit, and official Dec-2026 standard validity annotations.
- Verify offline with `python -B extended_results/replay_task06_v33.py`.

---

## What's New in `v4.8.0`

- Added **`extended_results/task07_v34_*`** (2,016 formal + 216 isolated-dev `T = 0` runs; cumulative archive: **193,734** formal/control runs + **936** dev early-stopping runs across all 12 fine-tuned trajectories): completes full **3-model × 2-seed `{102, 2026}`** symmetry on Step 2 (native `chat_template` `A_700` + `dev-24` early stopping) across `Qwen3.5-4B`, `Qwen3.5-2B`, and cross-family `MiniCPM3-4B`.
- Verify offline with `python -B extended_results/replay_task07_v34.py`.
