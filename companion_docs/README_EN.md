# Minimal CPU Reproducibility & Schema-Audit Companion (`v0.2` Documentation)

> **Scope & Epistemic Boundary**: This documentation accompanies Codex's verified minimal CPU software replay bundle (`最小CPU复现包_v0_2`, `replay.py`), which executes **0 GPU / LLM inference calls**, contains **0 copyrighted Chinese standard PDFs**, and uses **6 fictional synthetic items (`SYN-01`–`SYN-06`) across 3 synthetic source clusters (`FICT-A`–`FICT-C`) with 24 simulated logs**. It demonstrates software determinism of our locked closed-set parser and source-cluster bootstrap estimator only (`not_a_real_model_efficacy_result: true`), **not** empirical model efficacy or statistical power.

---

## 1. Quickstart (Pure CPU Software Replay)

### Requirements
- Python **3.10+** and **NumPy** (`numpy`), zero network calls, zero PyTorch/GPU dependencies.

### Run Replay
From inside the minimal replay bundle directory (`计划/双人协作_20261203/outputs/Codex回报/最小CPU复现包_v0_2` or your exported repo root):

```bash
python -B replay.py
```

Or from the workspace root with the project virtual environment:

```powershell
.venv\Scripts\python.exe -B 计划\双人协作_20261203\outputs\Codex回报\最小CPU复现包_v0_2\replay.py
```

### Expected Verified Output Behavior
`replay.py` executes:
1. Cryptographic SHA-256 verification of all 7 bundled files against `MANIFEST.json`;
2. `formal_parse.selfcheck()` (11 assertions separating strict last-line closed-set matching `parse_last()` from requested template compliance `requested_prefix_structure`, plus boundary guards on `not_eos`, `role_echo`, `multiple_markers`, `empty`, and `no_unique_closed_final_line`);
3. Replay of all 24 simulated generations (`simulated_runs.jsonl`) across `sim_base` and `sim_high_lr`;
4. Illustrative 3-cluster bootstrap calculation (`intervals(..., replicates=2000)`) and edge-case assertion (`intervals([0, 0], ['A', 'B'], replicates=200)` returning `[0.0, 0.0]`);
5. Prints a single deterministic JSON summary to `stdout` with `"passed": true, "synthetic_only": true, "real_GPU_calls": 0, "records": 24, "parser_selfchecks": 11, "not_a_real_model_efficacy_result": true`.

---

## 2. Exact Provenance of Locked Functions (`MANIFEST.json`)

The minimal bundle mirrors exact verbatim production parsing and statistical functions—not simplified approximations:

| File | Frozen Source Origin | Verified Functions |
|---|---|---|
| `formal_parse.py` | `脚本/run_prefix_diagnostic.py` (`8f43b482adbc26f1...`) | `parse_last` (`5d710baa...`), `score` (`9630f9b9...`), `selfcheck` (`330c6354...`) |
| `answers.py` | `脚本/评测/answers.py` (`d88650b00dd4d0e4...`) | `norm`, `polarity`, `core`, `judge`, `judge_number`, `judge_option` |
| `formal_statistics.py` | `脚本/phase2_statistics.py` (`c4dde51c20dfd333...`) | `intervals` (`5b08a0ca...`: shared-resample item-weighted percentile cluster bootstrap with optional Bonferroni family interval) |

> **Note on Stage-1 Weighted Failure Accounting**: Stratified-weighted failure audit estimation (incorporating finite-population Hoeffding 95% bounds over `240` identity-masked samples) is handled separately by `analyze_annotations.py` on the blinded Stage-1 ledger and is intentionally decoupled from the synthetic replay bundle.

---

## 3. Repository Companion Guides

- [`DATA_DICTIONARY.md`](DATA_DICTIONARY.md): Complete schema specification for benchmark items (`original / counterfactual / paraphrase / distractor`), raw generation logs, `score()` diagnostic flags, and `intervals()` outputs.
- [`DOMAIN_ADAPTATION_GUIDE.md`](DOMAIN_ADAPTATION_GUIDE.md): Step-by-step protocol for porting the four-track contamination-isolated audit and closed-set format separation to any rule-governed domain (agronomy, food safety, clinical triage, veterinary quarantine, or engineering compliance).

---

## 4. Citation, Standards Access & Licensing Guidance

- **Code & Documentation**: Recommended release under MIT License; synthetic benchmark schemas under CC-BY-4.0.
- **Chinese Agricultural Standards**: No third-party copyrighted standard PDFs are redistributed in this repository. Official texts are publicly searchable and accessible via China's official standard portals: National Standard Public Service Platform (`https://openstd.samr.gov.cn/`) and Local Standard Filing Portal (`https://dbba.sacinfo.org.cn/`).
- **Manuscript Reference**: Accompanying manuscript `v0.9.2` (*Separating Format Compliance from Rule Faithfulness under Domain QLoRA Fine-Tuning: A Multi-Variant Diagnostic Benchmark for Chinese Mango Agronomy Decision Support*).
