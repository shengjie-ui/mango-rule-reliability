"""Synthetic CPU replay using the actual frozen parser/statistics functions; no inference imports."""
from pathlib import Path
from collections import defaultdict, Counter
import json, math, hashlib
from formal_parse import parse_last, score, selfcheck
from formal_statistics import intervals

HERE=Path(__file__).resolve().parent

def main():
    manifest=json.loads((HERE/'MANIFEST.json').read_text(encoding='utf-8'))
    for rel,expected in manifest['files_sha256'].items():
        assert hashlib.sha256((HERE/rel).read_bytes()).hexdigest()==expected, rel
    items_doc=json.loads((HERE/'synthetic_items.json').read_text(encoding='utf-8-sig'))
    assert items_doc['meta']['fictional_synthetic_only'] is True
    items={x['item_id']:x for x in items_doc['items']}
    rows=[json.loads(x) for x in (HERE/'simulated_runs.jsonl').read_text(encoding='utf-8-sig').splitlines() if x.strip()]
    assert len(items)==6 and len(rows)==24
    assert selfcheck()==11
    # Distinguish literal candidate final-line acceptance from requested style compliance.
    assert parse_last('不达标',['达标','不达标'],'eos')==('不达标','ok')
    assert parse_last('答案：达标\n答案：不达标',['达标','不达标'],'eos')[0] is None
    assert not score('不达标',['达标','不达标'],'不达标','eos','B')['requested_prefix_structure']
    metrics=defaultdict(Counter);by=defaultdict(list)
    for r in rows:
        item=items[r['item_id']];expected=item['variants'][r['variant']]['expected']
        s=score(r['text'],item['options'],expected,r['finish_reason'],'B')
        c=metrics[r['model']];c['n']+=1;c['correct']+=s['diagnostic_expected_match'];c['parseable']+=s['diagnostic_parseable']
        c[s['diagnostic_parse_status']]+=1
        by[r['model'],r['item_id']].append(float(s['diagnostic_expected_match']))
    models=sorted({r['model'] for r in rows})
    assert len(models)==2
    ids=sorted(items)
    values=[sum(by[models[1],iid])/len(by[models[1],iid])-sum(by[models[0],iid])/len(by[models[0],iid]) for iid in ids]
    result=intervals(values,[items[i]['cluster_id'] for i in ids],replicates=2000)
    assert result['source_clusters']==3 and result['items']==6
    assert math.isclose(result['difference'],sum(values)/6)
    assert intervals([0,0],['A','B'],replicates=200)['ci95']==[0.,0.]
    out={'passed':True,'synthetic_only':True,'real_GPU_calls':0,'records':24,
         'parser_selfchecks':11,'metrics':dict(metrics),'illustrative_pairing':result,
         'not_a_real_model_efficacy_result':True}
    print(json.dumps(out,ensure_ascii=True))

if __name__=='__main__':
    main()
