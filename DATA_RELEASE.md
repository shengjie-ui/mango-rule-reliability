# Released data and exclusions

The released JSONL files contain stable anonymous record, item and source-cluster IDs, model/family/phase/condition labels, generation seeds, finish reasons, parse states, answer/gold/target option indices, strict scores, human-review labels, and provenance hashes. Raw source/generation text and identifying local paths are excluded. Source-file hashes enable local provenance matching; the private mapping is not shipped.

The formal cohort has **167,400** records: 54,000 primary `Qwen3.5-4B` runs (`data/formal_scored_records.jsonl`) and 113,400 runs across `Qwen3.5-2B`, `MiniCPM3-4B` and `Phi-3.5-mini` (`data/multifamily_formal_scored_records.jsonl.gz`, gzip-compressed to keep every single file well below GitHub's 50 MB limit). The 240 primary AI-audit label rows overlap the controlled formal output population; they are not new model runs. The 600 independent human blind-review annotations (`R1`: 240 items; `R2–R4`: shared 120-item subset) are anonymized labels from the same stratified pool. The 184 Stage-2 records are development data, not independent confirmation.

The weighted audit includes sampling strata, selection probabilities, inclusion weights, the stateless estimator and exact expected domain estimates. Quote/evidence text is withheld. Scores and labels can be numerically replayed, but their semantic judgments cannot be independently verified from these derivatives alone.

No third-party standard PDFs or model weights are distributed. The MIT code/data license covers only original material present in this repository, not excluded copyrighted standards. Any downstream use must respect the rights attached to independently obtained source materials.
