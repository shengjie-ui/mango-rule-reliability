"""Validate completed AI annotations and estimate fixed-output-population rates. No model loading."""
from pathlib import Path
from collections import defaultdict
import argparse, hashlib, json, math, statistics

BASE = Path(__file__).resolve().parents[1]

def read(p):
    return json.loads(p.read_text(encoding='utf-8-sig'))

def lines(p):
    return [json.loads(x) for x in p.read_text(encoding='utf-8-sig').splitlines() if x.strip()]

def case_hash(row):
    body = {k:v for k,v in row.items() if k!='annotation'}
    return hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()

def validate(rows, mapping):
    original = {x['blind_id']:x for x in mapping}
    assert len(rows) == len(original) == len(mapping)
    assert len({r['blind_id'] for r in rows}) == len(rows)
    assert {r['blind_id'] for r in rows} == set(original)
    for r in rows:
        assert case_hash(r) == original[r['blind_id']]['case_sha256'], f'原文或金标变化: {r["blind_id"]}'
        a = r['annotation']
        assert a['complete'] is True, f'尚未标注完成: {r["blind_id"]}'
        assert a['primary_label'] in [f'L{i}' for i in range(7)]
        for flag in ['has_format_defect','has_content_error','has_explicit_correction']:
            assert a[flag] is None or (type(a[flag]) is int and a[flag] in [0,1])
        assert a['reasoning_status'] in ['substantive','absent','incomplete','unjudgeable']
        assert type(a['gold_dispute']) is bool
        assert isinstance(a['note'], str) and a['note'].strip(), '需判定说明'
        assert isinstance(a['evidence_quotes'], list)
        text = r['supplied_assistant_prefix'] + r['text']
        assert a['evidence_quotes'] or not text.strip(), '需原文引文'
        assert all(isinstance(q,str) and q.strip() and q in text for q in a['evidence_quotes'])
        label = a['primary_label']
        if label == 'L1':
            assert a['has_format_defect'] == 1 and a['has_content_error'] == 0
            assert a['reasoning_status'] == 'substantive'
        if label in ['L2','L3']:
            assert a['has_content_error'] == 1
        if label == 'L5':
            assert r['supplied_assistant_prefix'] and a['has_explicit_correction'] == 1 and a['has_content_error'] == 0

def estimate(cells):
    """Cells: (N_h, sampled binary outcomes). SRSWOR design, fixed finite population."""
    assert cells and all(0 < len(v) <= N for N,v in cells)
    total = sum(N for N,_ in cells)
    point = sum(N * statistics.mean(v) for N,v in cells) / total
    variance, concentration, singleton = 0., 0., False
    for N, values in cells:
        n = len(values)
        assert all(v in [0,1] for v in values)
        if n == N:
            continue
        singleton |= n == 1
        s2 = statistics.variance(values) if n > 1 else N/(N-1)*.25
        variance += (N/total)**2 * (1-n/N) * s2/n
        concentration += (N/total)**2/n
    se = math.sqrt(variance)
    # Independent stratified SRS, bounded labels: valid conservative bound without relying on observed variance.
    radius = math.sqrt(.5 * concentration * math.log(40))
    return {'estimate': point, 'sampling_se': se,
        'approx_design_ci95': [max(0,point-1.96*se), min(1,point+1.96*se)],
        'conservative_hoeffding_ci95': [max(0,point-radius), min(1,point+radius)],
        'population_records': total, 'sample_records': sum(len(v) for _,v in cells),
        'noncensus_singleton_variance_bounded': singleton}

def analyze(rows, mapping):
    byid = {r['blind_id']:r['annotation'] for r in rows}
    domains = defaultdict(list)
    for m in mapping:
        stage,family,condition,state = m['stratum_id'].split('/')
        sector = 'rationale' if stage=='rationale' else 'ordinary'
        for name in [sector, sector+'/'+family, stage+'/'+family+'/'+condition,
                     sector+'/'+family+'/'+state]:
            domains[name].append(m)
    result = {}
    metrics = {f'L{i}': (lambda a, i=i: int(a['primary_label']==f'L{i}')) for i in range(7)}
    metrics.update({'content_L2_or_L3': lambda a:int(a['primary_label'] in ['L2','L3']),
                    'gold_dispute': lambda a:int(a['gold_dispute'])})
    for flag in ['has_format_defect','has_content_error','has_explicit_correction']:
        metrics[flag+'_lower'] = lambda a, f=flag:int(a[f]==1)
        metrics[flag+'_upper'] = lambda a, f=flag:int(a[f]!=0)
        metrics[flag+'_unknown'] = lambda a, f=flag:int(a[f] is None)
    for name, mm in sorted(domains.items()):
        strata = defaultdict(list)
        for m in mm:
            strata[m['stratum_id']].append(m)
        for s, members in strata.items():
            assert len(members)==members[0]['n'], f'层不完整: {s}'
        result[name] = {metric: estimate([(members[0]['N'], [fn(byid[m['blind_id']]) for m in members])
                            for members in strata.values()]) for metric,fn in metrics.items()}
    return {'status': 'completed_AI_author_diagnostic', 'domains': result,
        'interpretation': 'All intervals pointwise descriptive, fixed 37800-record population conditional on given labels. No source/model extrapolation, no rescue of strict scores. Unknown flags use full-denominator lower/upper bounds. Approximate SE can be zero for constant sampled labels: inspect conservative interval. Resource thresholds do not trigger training automatically.',
        'independent_human_review': False, 'training_authorized_by_this_output': False}

def self_test():
    x=estimate([(100,[1,0]), (20,[1,1])])
    assert math.isclose(x['estimate'], 70/120)
    assert x['conservative_hoeffding_ci95'][0] <= x['estimate'] <= x['conservative_hoeffding_ci95'][1]
    assert estimate([(2,[1,0])])['sampling_se']==0
    assert estimate([(10,[1])])['noncensus_singleton_variance_bounded']
    # Exhaustive enumerate SRS selections: design estimate must average to true finite population mean.
    import itertools
    means=[estimate([(4,list(z)),(2,[1,0])])['estimate'] for z in itertools.combinations([1,1,0,0],2)]
    assert math.isclose(statistics.mean(means),.5)
    fake={'blind_id':'T','supplied_assistant_prefix':'','text':'正确', 'annotation':
          {'primary_label':'L0','has_format_defect':0,'has_content_error':0,'has_explicit_correction':0,
           'reasoning_status':'absent','evidence_quotes':['正确'],'note':'synthetic only','gold_dispute':False,'complete':True}}
    mapping=[{'blind_id':'T','case_sha256':case_hash(fake)}]
    validate([fake], mapping)
    fake['text']='篡改'
    try:
        validate([fake], mapping)
    except AssertionError:
        pass
    else:
        raise AssertionError('修改原文必须拒绝')
    print(json.dumps({'passed':True,'checks':['weighted mean','census variance','singleton bound','exhaustive SRS unbiasedness','schema','raw mutation rejected']}, ensure_ascii=True))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--labels',type=Path);p.add_argument('--self-test',action='store_true');args=p.parse_args()
    if args.self_test:
        self_test()
    else:
        assert args.labels, '需提供Gemini完成的240条JSONL；不得拿空白表生成结论'
        mapping=read(BASE/'work/身份与权重映射_不供标注者读取_v1.json')
        rows=lines(args.labels);validate(rows,mapping)
        out=analyze(rows,mapping)
        out['annotation_sha256']=hashlib.sha256(args.labels.read_bytes()).hexdigest()
        out['mapping_sha256']=hashlib.sha256((BASE/'work/身份与权重映射_不供标注者读取_v1.json').read_bytes()).hexdigest()
        target=BASE/'outputs/失效分账_加权结果_v1.json'
        target.write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
        print(str(target))
