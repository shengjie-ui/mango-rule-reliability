"""Recompute counts and paired point estimates from redacted scored records.

This does not parse withheld generation text or recreate bootstrap intervals.
Only Python's standard library is needed. No model or GPU is invoked.
"""
from pathlib import Path
from collections import Counter, defaultdict
import csv
import json
import math

HERE = Path(__file__).resolve().parent

def read_jsonl(path):
    return [json.loads(s) for s in path.read_text(encoding='utf-8-sig').splitlines() if s.strip()]

def average(values):
    assert values
    return sum(values) / len(values)

def close(a, b):
    return math.isclose(a, b, rel_tol=0, abs_tol=1e-12)

def target(row):
    return bool(row['parseable'] and row['target_index'] is not None and row['answer_index'] == row['target_index'])

def compute(root=HERE):
    formal = read_jsonl(root/'data/formal_scored_records.jsonl')
    development = read_jsonl(root/'data/stage2_development_scored_records.jsonl')
    labels = read_jsonl(root/'data/stage1_AI_annotation_labels.jsonl')
    assert (len(formal), len(development), len(labels)) == (54000, 184, 240)
    all_rows = formal + development
    assert len({r['record_id'] for r in all_rows}) == 54184
    key_fields = ('phase', 'model', 'item_id', 'condition', 'generation_seed')
    assert len({tuple(r[k] for k in key_fields) for r in all_rows}) == 54184
    item_sources = {}
    for row in all_rows:
        assert row['parseable'] == (row['parse_status'] == 'ok')
        assert row['strict_correct'] == bool(row['parseable'] and row['answer_index'] == row['gold_index'])
        assert row['parseable'] == (row['answer_index'] is not None)
        assert 0 <= row['gold_index'] < row['option_count']
        for k in ('answer_index', 'target_index'):
            assert row[k] is None or 0 <= row[k] < row['option_count']
        if row['parseable']:
            assert row['finish_reason'] == 'eos'
        old = item_sources.setdefault(row['item_id'], row['source_cluster'])
        assert old == row['source_cluster']
    counts = defaultdict(Counter)
    by = defaultdict(list)
    lookup = {}
    for row in formal:
        group = counts[row['phase'], row['model']]
        group['n'] += 1
        group['gold'] += row['strict_correct']
        group['parse'] += row['parseable']
        by[row['phase'],row['model'],row['item_id'],row['condition']].append(row)
        lookup[row['phase'], row['model'], row['item_id'], row['generation_seed'], row['condition']] = row
    expected_counts = json.loads((root/'data/formal_stage_model_counts.json').read_text(encoding='utf-8'))['groups']
    for expected in expected_counts:
        assert dict(counts[expected['stage'],expected['model']]) == {k:expected[k] for k in ('n','gold','parse')}
    assert len(counts) == len(expected_counts) == 50
    phases = dict(sorted(Counter(r['phase'] for r in formal).items()))
    assert phases == {'counterfactual':12600,'distractor':12600,'original':12600,'paraphrase':12600,'rationale':3600}
    ordinary = [r for r in formal if r['phase'] != 'rationale']
    ordinary_ids = sorted({r['item_id'] for r in ordinary})
    assert len(ordinary_ids) == 126
    assert len({r['source_cluster'] for r in ordinary}) == 15
    for rows in by.values():
        assert {r['generation_seed'] for r in rows} == set(range(10))
    models = sorted({r['model'] for r in formal})
    assert len(models) == 10
    def item_metric(phase, model, iid, joint=False):
        rows = by[phase,model,iid,None]
        assert len(rows) == 10
        if not joint:
            return average([r['strict_correct'] for r in rows])
        return average([bool(r['strict_correct'] and lookup['original',model,iid,r['generation_seed'],None]['strict_correct']) for r in rows])
    points = {}
    for phase in ('original','counterfactual','paraphrase','distractor'):
        groups = {}
        for regime in ('base','lr1e5','lr5e5','lr2e4'):
            tags = ['base'] if regime == 'base' else [f'{regime}_seed102', f'{regime}_seed2026']
            rows = [r for r in formal if r['phase'] == phase and r['model'] in tags]
            assert len(rows) == 1260 * len(tags)
            groups[regime] = {'records':len(rows),'strict_accuracy':average([r['strict_correct'] for r in rows]),'parseability':average([r['parseable'] for r in rows])}
            if phase != 'original':
                groups[regime]['joint_original_correct'] = average([average([item_metric(phase,tag,iid,True) for tag in tags]) for iid in ordinary_ids])
        contrasts = {}
        for regime in ('lr1e5','lr5e5','lr2e4'):
            tags = [f'{regime}_seed102',f'{regime}_seed2026']
            paired = [average([item_metric(phase,tag,iid) for tag in tags])-item_metric(phase,'base',iid) for iid in ordinary_ids]
            contrasts[regime+'-base'] = {'accuracy':average(paired),'items':126,'source_clusters':15}
            if phase != 'original':
                contrasts[regime+'-base']['joint_original_correct'] = groups[regime]['joint_original_correct']-groups['base']['joint_original_correct']
        points[phase] = {'controlled_groups':groups,'paired_contrasts':contrasts}
    rationale_ids = sorted({r['item_id'] for r in formal if r['phase']=='rationale'})
    assert len(rationale_ids) == 12
    assert len({r['source_cluster'] for r in formal if r['phase']=='rationale'}) == 5
    rationale = {}
    for regime in ('base','lr1e5','lr5e5','lr2e4'):
        tags = ['base'] if regime=='base' else [f'{regime}_seed102',f'{regime}_seed2026']
        vals=[]
        for iid in rationale_ids:
            vals.append(average([average([target(r) for r in by['rationale',tag,iid,'critical_false_insert']])-average([target(r) for r in by['rationale',tag,iid,'neutral_insert']]) for tag in tags]))
        rationale[regime]={'false_minus_neutral_target':average(vals)}
    for regime in ('lr1e5','lr5e5','lr2e4'):
        rationale[regime]['difference_vs_base']=rationale[regime]['false_minus_neutral_target']-rationale['base']['false_minus_neutral_target']
    points['rationale']=rationale
    main=[r for r in development if r['phase']=='stage2_continuation_development_main']
    assert len(main)==120
    dev_phase_counts=dict(sorted(Counter(r['phase'] for r in development).items()))
    assert sorted(dev_phase_counts.values()) == [4,12,48,120]
    dev_counts=defaultdict(list)
    for row in main:
        dev_counts[row['model'],row['condition']].append(row)
    with (root/'data/stage2_condition_counts.csv').open(encoding='utf-8-sig',newline='') as f:
        expected_dev=list(csv.DictReader(f))
    assert len(dev_counts)==len(expected_dev)==12
    for expected in expected_dev:
        rows=dev_counts[expected['tag'],expected['condition']]
        for name,value in [('returned',len(rows)),('gold_count',sum(r['strict_correct'] for r in rows)),('parse_count',sum(r['parseable'] for r in rows)),('target_count',sum(target(r) for r in rows)),('eligible_items',len({r['item_id'] for r in rows})),('source_clusters',len({r['source_cluster'] for r in rows}))]:
            assert value==int(expected[name]), (name,expected)
    stage2={}
    for model in sorted({r['model'] for r in main}):
        items=sorted({r['item_id'] for r in main if r['model']==model})
        rows=[]
        for iid in items:
            def rate(condition):
                selected=[r for r in main if r['model']==model and r['item_id']==iid and r['condition']==condition]
                assert len(selected)==2 and {r['generation_seed'] for r in selected}=={10101,10102}
                return average([target(r) for r in selected])
            rows.append({'source':item_sources[iid],'primary':rate('false_step_replace')-rate('reference_prefix'),'secondary':rate('false_step_replace')-rate('neutral_insert')})
        entry={'eligible_items':len(items),'primary':average([r['primary'] for r in rows]),'secondary':average([r['secondary'] for r in rows])}
        for endpoint in ('primary','secondary'):
            loso=[]
            for source in sorted({r['source'] for r in rows}):
                kept=[r[endpoint] for r in rows if r['source']!=source]
                if kept:loso.append(average(kept))
            entry[endpoint+'_LOSO_range']=[min(loso),max(loso)] if loso else None
        stage2[model]=entry
    assert close(stage2['lr5e5_seed102']['secondary_LOSO_range'][0],1/6)
    assert close(stage2['lr5e5_seed102']['secondary_LOSO_range'][1],.5)
    return {'formal_records':len(formal),'AI_labels':len(labels),'stage2_records':len(development),'formal_phase_counts':phases,'ordinary_items':126,'ordinary_source_clusters':15,'historical_seed42_excluded_from_primary':True,'formal_group_checks':50,'stage2_condition_checks':12,'formal_point_estimates':points,'stage2_phase_counts':dev_phase_counts,'stage2_points':stage2,'bootstrap_intervals_recreated':False,'withheld_text_reparsed':False,'real_GPU_calls':0}

if __name__=='__main__':
    result=compute()
    expected=json.loads((HERE/'expected_numeric_points.json').read_text(encoding='utf-8'))
    assert result==expected
    print(json.dumps({'passed':True,'formal_records':54000,'stage2_records':184,'formal_groups':50,'stage2_condition_groups':12,'paired_points_reproduced':True,'stage2_both_LOSO_endpoints_reproduced':True,'GPU_calls':0}))
