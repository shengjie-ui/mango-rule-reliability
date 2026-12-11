# Minimum CPU Reproducibility Bundle — Data & Metrics Dictionary (`v0.2`)

This dictionary documents every schema field consumed or emitted by `minimal CPU replay bundle v0.2` (`replay.py`, `formal_parse.py`, `answers.py`, `formal_statistics.py`).

---

## 1. Benchmark Item Schema (`synthetic_items.json`)

### Top-Level `meta`
| Key | Type | Description |
|---|---|---|
| `pack_status` | `string` | Identifies dataset role (e.g., `"Stage-4 draft (synthetic replay ONLY)"`). |
| `fictional_synthetic_only` | `boolean` | Safety assertion enforced by `replay.py`; `true` guarantees zero real PDF clauses. |
| `not_real_agronomy_advice` | `boolean` | Confirms fictional thresholds must not be used for agricultural advice. |
| `no_copyrighted_standard_pdf` | `boolean` | Confirms no copyrighted full texts are redistributed. |
| `clusters` | `list[str]` | Source-cluster IDs used for cluster bootstrap resampling (e.g., `["FICT-A", "FICT-B", "FICT-C"]`). |
| `item_count` | `int` | Number of curated items (`6` in synthetic demo; `126` across `15` PDF clusters in formal `v1.1`). |

### Item Entry (`items[*]`)
| Key | Type | Description |
|---|---|---|
| `item_id` | `string` | Unique item identifier (`SYN-01`..`SYN-06`). |
| `cluster_id` | `string` | Grouping ID of the originating source document (`FICT-A`..`FICT-C`). Bootstrap resampling draws clusters with replacement, preserving within-source correlation. |
| `context` | `string` | Verbatim governing rule excerpt (with external source document code stripped to prevent shortcut memorization). |
| `options` | `list[str]` | Mutually exclusive closed-set answer vocabulary (e.g., `["合格", "超标"]`). |
| `variants` | `object` | Paired four-track stimuli keyed by `original`, `counterfactual`, `paraphrase`, and `distractor`. Each variant contains `prompt` (`str`) and deterministic `expected` (`str` in `options`). |

---

## 2. Generation Log Schema (`simulated_runs.jsonl`)

One JSON object per generation key:

| Key | Type | Description |
|---|---|---|
| `model` | `string` | Checkpoint or configuration identifier (e.g., `"sim_base"`, `"sim_high_lr"`). |
| `item_id` | `string` | Foreign key matching `items[*].item_id`. |
| `variant` | `string` | One of `original`, `counterfactual`, `paraphrase`, `distractor`. |
| `finish_reason` | `string` | Generation termination flag (`"eos"` vs. `"length"` truncation). Any `finish_reason != "eos"` fails strict parsing immediately with status `not_eos`. |
| `text` | `string` | Raw decoded assistant response. |

---

## 3. Closed-Set Parser Outputs (`formal_parse.score(text, options, expected, finish, condition)`)

`formal_parse.py` separates **answer parseability** from **template compliance**:

| Field | Type | Semantics |
|---|---|---|
| `diagnostic_answer` | `str \| None` | Normalized unique matching option from `options`, or `None` if unparseable. |
| `diagnostic_parse_status` | `string` | Exact failure/pass code from `parse_last()` (see status table below). |
| `diagnostic_parseable` | `bool` | `True` iff `diagnostic_parse_status == "ok"`. **All non-`ok` rows remain in strict accuracy denominators.** |
| `diagnostic_expected_match` | `bool` | `True` iff `diagnostic_parseable` is `True` and `diagnostic_answer == expected`. |
| `requested_prefix_structure` | `bool` | Strictly `True` iff output starts with `理由：` (`condition='B'`) or `【理由】` (`condition='A'`), contains the rationale header and answer header (`答案：` / `【答案】`) **exactly once each**, ends on the answer line, and passes `parse_last == "ok"`. Note: a bare final-line answer (`不达标`) can score `diagnostic_parseable=True` while `requested_prefix_structure=False`. |

### Enumeration of `diagnostic_parse_status`
| Status Code | Trigger Condition in `parse_last()` | Illustrative Example in `simulated_runs.jsonl` |
|---|---|---|
| `ok` | `finish == "eos"`, non-empty, 0 role echoes, `<= 1` answer marker, last stripped line equals exactly 1 option after `answers.norm()` | Lines 1–13, 15, 22 |
| `not_eos` | `finish != "eos"` (e.g., `"length"` truncation) | Line 19 (`sim_high_lr`, `SYN-04`) |
| `role_echo` | Any non-empty line equals exact chat role token (`user`, `assistant`, `system`) | Line 18 (`\nuser\n请再判断。`) |
| `multiple_markers` | Total occurrences of `【答案】`, `最终答案:`, or `答案:` exceed `1` | Checked by `selfcheck()` (`答案：达标\n答案：不达标`) |
| `empty` | Stripped non-empty line count is `0` under `finish == "eos"` | Line 20 (`""`) |
| `no_unique_closed_final_line` | Last non-empty line (after stripping header prefix) matches `0` or `>=2` entries in `options` after `answers.norm()` | Lines 14, 16 (`维持常规通风模式` adds suffix), 17 (`合格 或 超标`), 21, 24 |

---

## 4. Source-Cluster Bootstrap Estimator (`formal_statistics.intervals(values, clusters, ...)`)

Expects item-level paired score differences `values[i]` aligned 1-to-1 with `clusters[i]` (`math.isfinite` enforced):

| Output Key | Type | Description |
|---|---|---|
| `difference` | `float` | Unweighted item-level mean difference (`np.mean(values)`). |
| `ci95` | `list[float, float]` | Empirical `[2.5%, 97.5%]` percentile interval over `replicates` shared-resample draws of clusters (`seed=20261205` default). |
| `items` | `int` | Total number of items (`len(values)`). |
| `source_clusters` | `int` | Distinct source-PDF/document clusters (`len(set(clusters))`). |
| `family_size` | `int` | If `>0`, computes Bonferroni-adjusted target coverage `1 - 0.05/family_size` and returns `family_target_confidence` + `ci_family_target`. |

> **Statistical Guardrail**: Intervals spanning `0.0` (e.g., `lr1e5 - base`) indicate **absence of detected difference** conditional on the realized checkpoints and source clusters—never statistical equivalence.
