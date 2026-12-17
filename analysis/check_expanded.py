# Reproduce the archived screening and assisted forms before tracing agent inputs.
"""Reproduce the sample, coding boundaries, and combined AGE and assessment denominators."""
import argparse, csv, hashlib, json
from pathlib import Path
from collections import Counter
root=Path(__file__).resolve().parents[1]
def rows(f):
    with (root/f).open(encoding='utf-8-sig', newline='') as h:
        return list(csv.DictReader(h))
def indexed(f,field):
    v=rows(f)
    m={z[field]:z for z in v}
    assert len(v)==len(m)
    return m
arg=argparse.ArgumentParser(description=__doc__)
arg.add_argument('--write',action='store_true')
args=arg.parse_args()
def check(name,v):
    fn=('data/' if name=='reassessment_flow' else 'methodology/baseline/')+name+'.csv'
    if args.write:
        with (root/fn).open('w',encoding='utf-8-sig',newline='') as h:
            writer=csv.DictWriter(h,fieldnames=v[0].keys())
            writer.writeheader()
            writer.writerows(v)
    assert rows(fn)==[{k:str(x) for k,x in z.items()} for z in v],fn
screen=indexed('methodology/early_exclusion_screen.csv','candidate_id')
tri={z['candidate_id']:z['priority_group'] for z in rows('methodology/abstract_triage.csv')}
def stratum(r):
    return ('missing_'+screen[r]['queue']) if tri[r]=='missing' else tri[r]
def ranked_id(r):
    return hashlib.sha256(('KAIS-AGE-2026-12-16|'+r).encode()).hexdigest()
bands=sorted({stratum(r) for r in tri if tri[r]!='same_sentence'})
chosen=[r for b in bands for r in sorted((i for i in tri if stratum(i)==b),key=ranked_id)[:10]]
first={'R'+z['screening_rank'].zfill(5) for z in rows('methodology/eligibility_cases.csv')}
priority={i for i in tri if stratum(i)=='same_sentence'}
ledger=indexed('methodology/screening_reassessment.csv','record')
assert (len(screen),len(tri),len(first),len(priority),len(chosen),len(set(tri)-set(ledger)))==(1160,1034,6,65,70,899)
assert set(ledger)==set(chosen)|priority|first
flow=[]
for g in ['first_six','same_sentence']+bands+['sample','total']:
    group=[z for i,z in ledger.items() if z['group']==g or g=='total' or (g=='sample' and i in chosen)]
    flow.append(dict(group=g,records=len(group),**{key:sum(z[field]==key for z in group)
      for field,items in [('source_type',('full_text','abstract','metadata')),('status',('include','exclude','duplicate','unresolved'))] for key in items}))
    assert sum(flow[-1][k]for k in ('include','exclude','duplicate','unresolved'))==len(group)
    assert sum(flow[-1][k]for k in ('full_text','abstract','metadata'))==len(group)
check('reassessment_flow',flow)
cats=dict(R='document_retrieval',G='knowledge_graph',O='ontology_semantic_web',L='learner_model',C='competency_outcome')
def code(ks):
    ks=set(ks)
    return '|'.join(k for k in cats if k in ks) or '-'
def as_set(v):
    assert v and (v=='-' or set(v.split('|'))<=cats.keys())
    return set() if v=='-' else set(v.split('|'))
def yn(test):
    return 'yes' if test else 'no'
actor=[z for z in rows('methodology/baseline/input_actions.csv') if z['definition']=='actor']
main={z['study_id']:z for z in json.loads((root/'methodology/baseline/review_extraction.json').read_text(encoding='utf-8-sig'))}
checks={r['record_id']:r for r in rows('data/comparison_scope.csv') if r['sample']=='main_learner'}
papers=indexed('data/papers.csv','study_id')
assert main.keys()==papers.keys() and len(main)==168
allrows=[]
for i,z in sorted(main.items()):
    levels=z['grounding_levels']
    active=code(k for k,v in cats.items() if levels[v] in [4,5])
    tested=code(k for k,v in cats.items() if levels[v]==5)
    act=[r for r in actor if r['study_id']==i]
    if act:
        assert {r['mechanism'] for r in act}=={cats[k] for k in as_set(active)}
    def count(f):
        return code(k for k,m in cats.items() if any(r['mechanism']==m and r[f]=='1' for r in act))
    q=checks.get(i,{})
    typ='module' if q.get('component_rule')=='yes' else 'policy' if q.get('policy_rule')=='yes' else 'none'
    allrows.append(dict(record=i,group='reference',citation=papers[i]['bibkey'],active=active,tested=tested,
        technical=yn('technical_output' in z['outcome_type']),common=yn(act),action_tests=count('test_on_action'),
        action_comparisons=count('component_on_action'),learner=yn(i in checks),delayed=yn(z['delayed_retention']=='yes'),learner_comparison=typ))
from check_author_source import additions, actor_sets, partial
assert partial=={i for i,r in ledger.items() if r['status']=='unresolved'}
ids={r['doi'].lower() for r in papers.values() if r['doi']}
for i,z in sorted(ledger.items()):
    assert z['group']==('first_six' if i in first else stratum(i))
    assert z['reason'] and z['locator'] and z['title']
    if z['status']!='include':
        assert not z['citation'] and not z['active']
        continue
    assert z['source_type']=='full_text' and z['citation'] and z['url'] and z['findings']
    if z['doi']:
        assert z['doi'].lower() not in ids
        ids.add(z['doi'].lower())
    common=z['shared_action'] not in ('','-','?')
    if i in additions:
        checked,*sets=actor_sets(i,z['technical']=='yes')
        assert common==checked,i
        for key,vals in zip(('active','tested','action_tests','action_comparisons'),sets):
            assert z[key]==code(vals),(i,key,vals)
    assert z['shared_action'] and z['learner_comparison'] in ('none','policy','module','narrow')
    allrows.append({k:yn(common) if k=='common' else z[k] for k in allrows[0]})
assert len({r['citation'] for r in allrows})==len(allrows)
for z in allrows:
    u,t,a,v=[as_set(z[k]) for k in ['active','tested','action_tests','action_comparisons']]
    assert v<=a<=t<=u,z['record']
    if z['common']=='yes':
        assert z['technical']=='yes' and len(u)>=2
    else:
        assert not a
    assert z['learner']=='yes' or (z['delayed']!='yes' and z['learner_comparison']=='none')
check('expanded_papers',allrows)
def summary(name,rr):
    m=[z for z in rr if len(as_set(z['active']))>=2 and z['technical']=='yes']
    c=[z for z in m if z['common']=='yes']
    l=[z for z in rr if z['learner']=='yes']
    return dict(sample=name,papers=len(rr),**{k:sum(k in as_set(z['active']) for z in rr) for k in cats},
        technical=sum(z['technical']=='yes' for z in rr),multi=len(m),complete_anywhere=sum(as_set(z['active'])==as_set(z['tested']) for z in m),
        decision=len(c),anywhere=sum(z['tested']!='-' for z in c),on_decision=sum(z['action_tests']!='-' for z in c),
        complete_decision=sum(as_set(z['action_tests'])==as_set(z['active']) for z in c),
        varied=sum(z['action_comparisons']!='-' for z in c),
        learner_input=sum('L' in z['active'] for z in c),learner_change=sum('L' in z['action_comparisons'] for z in c),
        scores=len(l),active_scores=sum(z['active']!='-' for z in l),delayed=sum(z['delayed']=='yes' for z in l),
        component=sum(z['learner_comparison'] in ('narrow','module') for z in l),
        single=sum(z['learner_comparison']=='narrow' for z in l),policy=sum(z['learner_comparison']!='none' for z in l))
groups=[('reference',allrows[:168]),('first_six',[r for r in allrows if r['record'] in first]),
    ('priority',[r for r in allrows if r['record'] in priority]),('sample',[r for r in allrows if r['record'] in chosen]),
    ('additions',allrows[168:]),('expanded',allrows)]
summaryrows=[summary(name,rr) for name,rr in groups]
check('expanded_counts',summaryrows)
matrix=[]
for name,rr in groups:
    selected=[r for r in rr if r['common']=='yes']
    for k in cats:
        matrix.append(dict(sample=name,mechanism=cats[k],**{f:sum(k in r[f] for r in selected)
            for f in ('active','tested','action_tests','action_comparisons')}))
check('expanded_inputs',matrix)
for x in [summaryrows[0],summaryrows[-2],summaryrows[-1]]:
    print(' '.join(str(k)+'='+str(v) for k,v in x.items()))
print('Delayed:',[z['record'] for z in allrows if z['delayed']=='yes'])
print('Changed on decision:',[z['record'] for z in allrows if z['action_comparisons']!='-'])
