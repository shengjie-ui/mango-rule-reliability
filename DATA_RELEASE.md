# Released data and exclusions

The released JSONL files contain stable anonymous record, item and source-cluster IDs, model/phase/condition labels, generation seeds, finish reasons, parse states, answer/gold/target option indices, strict scores and provenance hashes. Raw source/generation text and identifying local paths are excluded. Source-file hashes enable local provenance matching; the private mapping is not shipped.

The formal cohort has54,000 records. The240 Stage-1 label rows overlap the controlled formal output population (37,800); they are not new model runs. The184 Stage-2 records are development data, not independent confirmation. The168 structural skip keys are not generation records. The185 historical attempts include one failed attempt; scored files include184 returned records.

The weighted audit includes sampling strata, selection probabilities, inclusion weights, the stateless estimator and exact expected domain estimates. Quote/evidence text is withheld. Scores and labels can be numerically replayed, but their semantic judgments cannot be independently verified from these derivatives alone.

No third-party standard PDFs or model weights are distributed. The code/data license covers only original material present in this repository, not excluded copyrighted standards. Any downstream use must respect the rights attached to independently obtained source materials.
