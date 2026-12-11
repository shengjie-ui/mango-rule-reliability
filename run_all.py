"""Run every shipped CPU verification. No inference or network access."""
from pathlib import Path
import subprocess,sys,json
root=Path(__file__).resolve().parent
for script in ('verify_archive.py','minimal_cpu_v0_2/replay.py','numeric_replay.py'):
    subprocess.run([sys.executable,'-B',str(root/script)],check=True,cwd=root)
print(json.dumps({'all_checks_passed':True,'GPU_calls':0,'raw_text_reparsed':False,'bootstrap_intervals_recreated':False}))
