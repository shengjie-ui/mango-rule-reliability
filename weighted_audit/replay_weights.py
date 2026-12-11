from pathlib import Path
import hashlib,json
from estimator import analyze
r=Path(__file__).resolve().parent
manifest=json.loads((r/'MANIFEST.json').read_text(encoding='utf-8'))
for name,h in manifest['files_sha256'].items():assert hashlib.sha256((r/name).read_bytes()).hexdigest()==h,name
d=json.loads((r/'sampling_design.json').read_text(encoding='utf-8'));labels=json.loads((r/'AI_labels.json').read_text(encoding='utf-8'))
out=analyze(labels,d['mapping']);expected=json.loads((r/'expected_numeric_results.json').read_text(encoding='utf-8'))
assert out==expected
print(json.dumps({'passed':True,'sampled_AI_labels':240,'finite_output_population':37800,'reproduced_domains':len(out['domains']),'GPU_calls':0,'text_evidence_not_distributed':True}))
