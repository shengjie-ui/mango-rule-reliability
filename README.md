# Mango Rule Reliability

[中文说明](README_zh.md)

A CPU-only method and numeric replay toolkit for auditing rule-execution reliability, output parseability and visible-rationale perturbations in a Chinese mango-agronomy evaluation. The code separates strict correctness from parseability and keeps formal evaluations, AI audit labels and development diagnostics distinct.

## Quick start

```bash
git clone https://github.com/shengjie-ui/mango-rule-reliability.git
cd mango-rule-reliability
python -m pip install -r requirements-replay.txt
python -B run_all.py
```

Python 3.12 and NumPy 2.3.5 are the pinned CPU replay environment. No CUDA, model weights, LLM API key or training framework is required. The entry point does not invoke a model or a GPU. GitHub Actions runs the same verification on Windows and Linux; the Actions tab records its actual status.

## Included checks and data

| Material | Count | What the check establishes |
|---|---:|---|
| Formal scored derivatives | 54,000 | Unique generation keys, score logic, 50 phase/model count groups and controlled paired point estimates |
| Stage-1 AI-author audit labels | 240 | Sampling design, weights and numerical reproduction of 61 domains |
| Stage-2 development scored derivatives | 184 | 52 references plus 132 continuations; 12 smoke continuations are excluded from the 120 main continuations |
| Synthetic parser replay | 24 records / 6 fictional items | Frozen parser behavior and example clustered statistics |
| Stage-2 paired endpoints | 4 regimes | Primary and secondary target shifts plus separate leave-one-source-out ranges |

The 54,000 formal rows contain 12,600 Original, 12,600 Counterfactual, 12,600 Paraphrase, 12,600 Distractor and 3,600 external-prefix rationale runs. The four main tasks cover 126 items and 15 source clusters; the rationale task covers 12 items and 5 clusters. Repeated generations are not independent benchmark items. Primary comparisons use training seeds102 and2026; historical seed42 is auxiliary. The 240 labels are sampled from formal outputs and are not additional model generations or external expert annotations.

## Layout

```text
run_all.py                   Unified verification entry point
numeric_replay.py            Real scored-record counts and paired point replay
expected_numeric_points.json
data/                        Redacted scored derivatives and audit summaries
weighted_audit/              Stratified sampling design and exact weighted estimator
minimal_cpu_v0_2/            Frozen parser/statistics code and fictional examples
schema_tools/                Four-track item structure validator
companion_docs/              Minimal-bundle dictionary and adaptation notes
MANIFEST.json                SHA-256 file lock
```

See [DATA_RELEASE.md](DATA_RELEASE.md), [RELEASE_SCOPE.md](RELEASE_SCOPE.md) and [REPRODUCIBILITY.md](REPRODUCIBILITY.md) before interpreting the outputs. `companion_docs/` documents the original minimal replay subset; this root README defines the scope of the complete release.

## Interpretation limits

These are scored, text-redacted derivatives. Actual prompts, generated text, token sequences, copyrighted standard PDFs, weights, private ID mappings and the manuscript are not included. The archive permits score aggregation and paired numerical checks, but not independent re-parsing of withheld text or complete training/inference reproduction. The real-record replay does not recreate every published bootstrap interval; it reproduces point estimates and Stage-2 sensitivity ranges. Synthetic bootstrap outputs are examples, not model performance evidence.

Stage-2 calibration did not pass. Unequal eligible item subsets must not be used for unconditional cross-model ranking. Visible-prefix responsiveness is not a direct measurement of latent chain-of-thought faithfulness, and absence of a detectable difference is not equivalence. No universal or cross-family claim is established by this single-family study.

## License and citation

Original repository code, documentation, synthetic examples and released score derivatives are provided under the [MIT License](LICENSE). Third-party standards and dependencies retain their own rights; this license does not grant rights to materials excluded from the repository. See [CITATION.md](CITATION.md) for software citation. No paper DOI is asserted.
