from pathlib import Path
import json, hashlib, gzip, subprocess, sys
r = Path(__file__).resolve().parent
m = json.loads((r / 'MANIFEST.json').read_text(encoding='utf-8'))
for name, h in m['files_sha256'].items():
    assert hashlib.sha256((r / name).read_bytes()).hexdigest() == h, name
for name, n in [('formal_scored_records.jsonl', 54000), ('format_ablation_scored_records.jsonl', 5040), ('stage1_AI_annotation_labels.jsonl', 240), ('stage1_human_review_4raters_labels.jsonl', 600), ('stage2_development_scored_records.jsonl', 184)]:
    assert sum(bool(l.strip()) for l in (r / 'data' / name).read_text(encoding='utf-8').splitlines()) == n, name
with gzip.open(r / 'data' / 'multifamily_formal_scored_records.jsonl.gz', 'rt', encoding='utf-8') as f:
    assert sum(bool(l.strip()) for l in f) == 113400, 'multifamily_formal_scored_records.jsonl.gz'
print(json.dumps({'passed': True, 'qwen4b_formal': 54000, 'multifamily_formal': 113400, 'format_ablation': 5040, 'AI_annotation_labels': 240, 'human_review_annotations': 600, 'stage2_development': 184, 'real_GPU_calls': 0}))
subprocess.run([sys.executable, '-B', str(r / 'weighted_audit/replay_weights.py')], check=True)
