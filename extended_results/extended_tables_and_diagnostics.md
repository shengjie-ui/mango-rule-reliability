# Extended Tables and Exploratory Diagnostics (v4.3.0)

This file consolidates all extended tables and exploratory diagnostics archived in place of a standalone Supplementary Materials document for the lean manuscript (*Agriculture*, MDPI). All primary records remain verifiable offline via `python -B run_all.py`.

---

## E1. Full 19-Source Chinese Mango Standard and Manual Inventory

| Document ID & Title | Type | Primary Topic | Cluster (Tier) | Formal | Dev (C) | Total | Premise Probes |
|---|---|---|---|---:|---:|---:|---:|
| DB4408/T 4–2023 *Qindou Mango* | Local Std | Cultivar & grading | S013 (A) | 9 | 6 | 15 | 0 |
| DB45/T 1552–2017 *Baise Mango* | Local Std | Cultivar & grading | — | 0 | 6 | 6 | 0 |
| DB46/T 408–2016 *Changjiang Mango* | Local Std | Cultivar & grading | S003 (B) | 14 | 1 | 15 | 0 |
| DB5307/T 12.1–2019 *Late-Maturing Mango Pt. 1* | Local Std | Cultivar & grading | S007 (A) | 8 | 0 | 8 | 2 |
| DB45/T 2756.2–2023 *Bactrocera dorsalis Control Pt. 2* | Local Std | Pest & disease | S004 (B) | 11 | 1 | 12 | 0 |
| DB46/T 699–2025 *Green Control of Mango Thrips* | Local Std | Pest & disease | S014 (B) | 7 | 3 | 10 | 0 |
| GB/T 17980.97–2004 *Fungicide Efficacy: Powdery Mildew* | Nat. Std | Pest & disease | — | 0 | 4 | 4 | 0 |
| GB/T 17980.98–2004 *Fungicide Efficacy: Anthracnose* | Nat. Std | Pest & disease | S015 (A) | 8 | 0 | 8 | 3 |
| DB46/T 176–2009 *Mango Production-Period Regulation* | Local Std | Cultivation & mgmt | S009 (B) | 13 | 1 | 14 | 0 |
| T/CSTC 0009–2024 *Sod Culture in Mango Orchards* | Assoc. Std | Cultivation & mgmt | S012 (A) | 8 | 0 | 8 | 4 |
| DB53/T 1275–2024 *Mango Germplasm Repositories* | Local Std | Quarantine & nursery | S005 (A) | 10 | 0 | 10 | 2 |
| GB/T 36856–2018 *Mango Nursery Quarantine* | Nat. Std | Quarantine & nursery | S011 (A) | 6 | 4 | 10 | 1 |
| DB46/T 589–2023 *Grade of Cold Injury for Mango* | Local Std | Agrometeorology | S002 (B) | 4 | 2 | 6 | 0 |
| DB46/T 655–2024 *Flowering High-Temperature Heat Stress* | Local Std | Agrometeorology | S006 (B) | 4 | 3 | 7 | 0 |
| DB5307/T 2–2019 *Severe Weather Forecast Guide* | Local Std | Agrometeorology | — | 0 | 6 | 6 | 0 |
| *Cold & Freeze Protection Manual* (Panzhihua, 2021) | Local Manual | Agrometeorology | S010 (B) | 7 | 0 | 7 | 0 |
| DB5104/T 177–2026 *Calcium Application in Mango* | Local Std | Nutrition & calcium | S001 (B) | 9 | 1 | 10 | 0 |
| DB45/T 1980–2019 *Preserved Mango Processing* | Local Std | Processing & analysis | S008 (A) | 8 | 0 | 8 | 0 |
| GB/T 40832–2021 *Mangiferin in Mango Leaves (HPLC)* | Nat. Std | Processing & analysis | — | 0 | 4 | 4 | 0 |
| **Total (19 documents; 15 formal clusters)** | **4 Nat / 13 Loc / 1 Assoc / 1 Man** | **7 domains** | **15 clusters (A: 57; B: 69)** | **126** | **42** | **168** | **12 (5 clusters)** |

---

## E2. Development-Set Parseable Agronomic Error Modes (P1–P6, N = 49 / 320 Runs)

| Mode | Description | Count (%) | Source Standard | Agronomic Failure Direction |
|---|---|---:|---|---|
| P1 | Fruit grade misclassification | 17 (34.7%) | DB46/T 408–2016 | Large *Tainong No. 1* fruit (Class I) misclassified as Extra Class (16) or Class II (1) |
| P2 | Negative cold-injury endpoint error | 13 (26.5%) | DB46/T 589–2023 | Boundary *I*_c = −0.3 assigned to moderate Class II instead of severe Class III |
| P3a | Missed thrips action threshold (CF) | 8 (16.3%) | DB46/T 699–2025 | Triggered pest density falsely ruled below threshold (missed timely spray) |
| P3b | Compliant spray count falsely rejected (CF) | 3 (6.1%) | DB46/T 699–2025 | 4th spray within seasonal cap of 5 falsely rejected as exceeding cap |
| P4 | Colloquial maturity miscalculation | 4 (8.2%) | DB46/T 176–2009 | "Seven-and-a-half-tenths" (7.5/10) misread as 6.5/10, rejecting valid harvest |
| P5 | Extraneous criteria injected | 2 (4.1%) | DB46/T 176–2009 | Rejected numeric-only maturity check for lacking unrequested visual cues |
| P6 | Spray target site mismatch | 2 (4.1%) | DB45/T 2756.2–2023 | Canopy/fruit spray falsely approved when clause required orchard-floor application |

---

## E3. S0 vs. S1 Exact Paired Output State Transitions

### Qwen3.5-4B (lr = 2e-4, 2,520 Exact Pairs)
| S0 State (Total, Share) | S1 Strict Parse | S1 U1 Missing | S1 U2 Inline 1-Tag | S1 U2 Inline 2+ Tags | S1 U3 Other | S1 U5 Trunc |
|---|---:|---:|---:|---:|---:|---:|
| Strict Parse (706, 28.02%) | 109 | 95 | 482 | 13 | 6 | 1 |
| U1 Missing Tag (1,536, 60.95%) | 179 | 325 | 951 | 53 | 28 | 0 |
| U2 Inline 1-Tag (213, 8.45%) | 17 | 30 | 157 | 8 | 1 | 0 |
| U3 Other Tagged (64, 2.54%) | 2 | 9 | 34 | 8 | 11 | 0 |
| U5 Length Trunc (1, 0.04%) | 1 | 0 | 0 | 0 | 0 | 0 |
| **S1 Column Total** | **308 (12.22%)** | **459 (18.21%)** | **1,624 (64.44%)** | **82 (3.25%)** | **46 (1.83%)** | **1 (0.04%)** |

### Qwen3.5-2B Cross-Scale Replication (lr = 2e-4, 1,260 Exact Pairs)
- **Strict parseability**: S0 18.97% -> S1 13.02% (**−5.95 pp**, 95% CI [−10.86, −1.74], 99% CI [−12.40, −0.63])
- **Strict accuracy**: S0 11.27% -> S1 6.03% (**−5.24 pp**, 95% CI [−9.06, −2.00], 99% CI [−10.38, −1.25])
- **Post-hoc single-newline accuracy**: S0 14.05% -> S1 7.14% (**−6.90 pp**, 95% CI [−10.42, −3.88], 99% CI [−11.51, −3.05])
- **Post-hoc relaxed last-tag accuracy**: S0 15.08% -> S1 10.71% (**−4.37 pp**, 95% CI [−7.61, −1.72], 99% CI [−8.67, −0.89])
- **Output buckets (N = 1,260/arm)**: S0 = PARSED 239 (18.97%), U1 309 (24.52%), U2 inline 90 (7.14%), U3 unmatched 622 (49.37%); S1 = PARSED 164 (13.02%), U1 7 (0.56%), U2 inline 32 (2.54%), U3 unmatched/duplicate-tag 1,054 (83.65%), length trunc 2, other 1. Key transitions: 265/309 (85.76%) of S0 U1 migrated to S1 U3; 116/239 (48.54%) of S0 PARSED migrated to S1 U3.

---

## E4. Exploratory External Premise Probes & Development-Phase Self-Rationale Calibration
- **External Premise Probes** (12 Tier A items, 5 clusters, 10,080 controlled runs; `figures/FigS3_premise_probes.png`): All four unfine-tuned base models strongly followed prefilled false premises (net target-hit sensitivity Delta_{F-N}: Qwen3.5-4B +60.83 pp, Phi-3.5-mini-instruct +60.00 pp, MiniCPM3-4B +53.33 pp, Qwen3.5-2B +34.17 pp; 0/600 L5 explicit premise refutations across all blind human ratings). However, post-fine-tuning shifts were severely confounded by parseability collapse (21.67% on Qwen3.5-2B and 14.58% on Phi-3.5-mini-instruct at 2e-4), and merely appending one irrelevant neutral sentence reduced gold accuracy by 24.17 pp (Qwen3.5-4B Base) and 37.50 pp (Qwen3.5-2B Base).
- **Development-Phase Self-Rationale Calibration** (12 separate dev items, 184 records, 5 prespecified criteria; `figures/FigS4_dev_calibration.png`): Qwen3.5-4B Base satisfied only 2/5 prespecified criteria (eligible coverage 7/12 < 8/12; reference parseability 92.86% < 95%; neutral-insert parseability shift +7.14 pp > 5 pp), while 5e-5 and 2e-4 satisfied 1/5 and 0/5 respectively. Consequently, no formal confirmation study was launched.
