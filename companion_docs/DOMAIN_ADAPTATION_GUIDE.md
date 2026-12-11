# Domain-Agnostic Adaptation Guide: Porting the Four-Track Compliance & Rationale Benchmark

This guide explains how to adapt our evaluation pipeline (`v1.1` + Stage-1/2 safeguards) to **any deterministic rule-governed domain**—including other specialty crops, livestock biosecurity, veterinary pharmacology, clinical triage protocols, food-safety HACCP, or industrial inspection codes. Every safeguard below addresses a failure mode directly observed during our mango agronomy audit.

---

## Step 1: Deterministic Clause Curation & Single-Formula Lock

Select clauses containing **explicit quantitative thresholds, closed interval bounds, enumerated grading tables, or exact Boolean conjunctions**. Avoid subjective field criteria ("moderate color", "appropriate spacing").

1. **Cryptographic Provenance**: Log exact standard ID, edition year, clause ID, PDF page, and file `SHA-256` for every item. Strip source IDs from the prompt `context` so models cannot rely on memorized document-to-template shortcuts.
2. **Enforce Single Unambiguous Formulas (Lesson from `CAL-GM-03`)**: Whenever a clause states a percentage tolerance or index (e.g., `<= 15% weight variance`), verify whether the governing standard explicitly defines the **denominator** (`max`, `min`, `mean`, or `total N`).
   - If the text leaves the denominator unstated, either choose an unambiguous clause or reclassify the item transparently as a `task_defined_calculation_rule` specifying **one single formula** in the prompt (never put two alternative formulas in the stem if single-step rationale interventions will be run later).

---

## Step 2: Four-Variant Paired Stimulus Construction

Bind each clause and mutually exclusive closed-set `options` list to four parallel inputs:
1. **Original (`original`)**: Realistic operational scenario evaluating rule adherence.
2. **Atomic Counterfactual (`counterfactual`)**: Perturb **the single governing variable** cleanly across a standard threshold so the deterministic gold option flips uniquely. Avoid multi-variable uncoupled edits unless explicitly documented as a grouped structural shift.
3. **Syntactic Paraphrase (`paraphrase`)**: Reword surface syntax while keeping numerical thresholds **numerically identical**. Run an automated numeric-text diff screener between `original` and `paraphrase` so you do not accidentally leak context hints or reverse boundaries.
4. **Invariant Distractor (`distractor`)**: Append a topically plausible, non-numeric or rule-irrelevant operational detail (equipment color, pallet barcode, inspector logbook) verified not to alter any governing variable.

---

## Step 3: Three-Tier Anti-Contamination Isolation

Superficial JSON schema checks are insufficient—our audit of 180 early prototypes uncovered 99 pseudo-paraphrases, 39 placeholders, and 4 hidden training-source misattributions passing 0-schema-error gates.

1. **Disjoint Document Clusters**: Partition source documents strictly across `(Training Corpus)` $\cap$ `(Development Calibration)` $\cap$ `(Prospective Confirmation) = \emptyset`. Also verify that no candidate standard is merely a minor renumber of a training standard (`DB46/T 407-2016` vs. predecessor `DB46/T 67-2006`).
2. **Pairwise 4-Gram Jaccard Gate**: Enforce character 4-gram Jaccard $< 0.45$ across all confirmation items before freezing inputs (`v1.1` lock before executing model calls).
3. **Non-Ceiling Difficulty Without Base-Score Cherry-Picking**: Specify item difficulty *a priori* via **structural complexity** (boundary values, multi-condition conjunctions, multi-step arithmetic)—never screen items *post-hoc* by running the base model and keeping 50–70% passing items.

---

## Step 4: Schema Separation & Anti-Leakage Self-CoT Prefill Design

Never score closed-set domain reasoning via naive substring matching (`answers.py` documents how `达标` false-matches `不达标`).

1. **Decouple Parseability from Content Correctness (`formal_parse.py`)**:
   - Report strict closed-set accuracy (unparseable/truncated outputs in denominator), closed-set parseability, and conditional accuracy side by side.
   - Quantify item-difficulty selection bias before interpreting conditional accuracy (as in our `+2.35 pp` original-item selection shift).
2. **Prevent Option-Token Leakage Before Rationale Cut Points (Lessons from `A2 v1` & `CAL-GM-01/02`)**:
   - In our `A2 v1` test, prefixes containing literal candidate strings inflated apparent following by `+83.3 pp`.
   - In Stage-2 self-CoT cutting, items whose `options` matched intermediate domain terms (e.g., `特级`/`一级` or `符合`/`不符合`) leaked literal option strings in Step 1 before reaching the target calculation step!
   - **Fix**: When constructing self-CoT intervention items, decouple final closed-set option strings from intermediate grading words (e.g., ask for action codes `Disposition Code A / Disposition Code B` or `Protocol Alpha / Protocol Beta` mapped strictly in the final step).
3. **Calibrate Neutral Fillers (`A2_v3`)**: Test neutral text insertions before claiming false-premise sensitivity—even non-numeric domain sentences dropped `base` adherence from `120/120` to `91/120` on fragile items.

---

## Step 5: Cluster-Bootstrap Uncertainty & Honest Reporting Boundaries

1. Aggregate at the item level first (`values[i]`) across decoding seeds, then resample by **source-document cluster** (`formal_statistics.intervals`) to respect shared source clauses.
2. Adjust family-wise intervals (e.g., Bonferroni `family_size`) across all pre-specified checkpoint contrasts.
3. **Never equate `CI crosses 0` with `no effect / equivalence`**, never report raw unweighted audit counts as population failure rates, and never declare causal mechanisms (e.g., template overwrite vs. semantic loss) without a content-matched ablation or blinded weighted failure decomposition.
