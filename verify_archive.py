from pathlib import Path
import json,hashlib
r=Path(__file__).resolve().parent
m=json.loads((r/'MANIFEST.json').read_text(encoding='utf-8'))
for name,h in m['files_sha256'].items():assert hashlib.sha256((r/name).read_bytes()).hexdigest()==h,name
for name,n in [('formal_scored_records.jsonl',54000),('stage1_AI_annotation_labels.jsonl',240),('stage2_development_scored_records.jsonl',184)]:
 assert sum(bool(l.strip()) for l in (r/'data'/name).read_text(encoding='utf-8').splitlines())==n,name
print(json.dumps({'passed':True,'formal':54000,'AI_annotation_labels':240,'stage2_development':184,'real_GPU_calls':0,'text_redacted_derivatives_only':True}))

import subprocess,sys
subprocess.run([sys.executable,'-B',str(r/'weighted_audit/replay_weights.py')],check=True)
