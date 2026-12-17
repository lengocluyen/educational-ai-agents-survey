"""Reproduce the reconciled survey, decision and exploratory screening tables.
Use --write to replace the derived tables. Default mode verifies the supplied files.
"""
import argparse,csv,json
from pathlib import Path
from selection_figure import selection_counts
from collections import Counter
root=Path(__file__).resolve().parents[1]
a=argparse.ArgumentParser(description=__doc__)
a.add_argument('--write',action='store_true')
args=a.parse_args()
def rows(name):
    with (root/name).open(encoding='utf-8-sig',newline='')as f:return list(csv.DictReader(f))
def index(rr,key='record'):
    out={x[key]:x for x in rr}
    assert len(out)==len(rr)
    return out
def dump(name,rr):
    path=root/'data'/(name+'.csv')
    if args.write:
        with path.open('w',encoding='utf-8-sig',newline='')as f:
            w=csv.DictWriter(f,fieldnames=rr[0]);w.writeheader();w.writerows(rr)
    assert rows(path)==[{k:str(v)for k,v in x.items()} for x in rr],name
def read(n):return json.loads((root/n).read_text(encoding='utf-8-sig'))
def yn(x):return 'yes' if x else 'no'
cats=dict(R='document_retrieval',G='knowledge_graph',O='ontology_semantic_web',L='learner_model',C='competency_outcome')
def as_set(q):
    u=set(q.split('|')) if q!='-' else set()
    assert u<=cats.keys() and q==('|'.join(k for k in cats if k in u) or '-'),q
    return u
initial=index(rows('methodology/initial_135.csv'))
meta=index(rows('methodology/metadata94.csv'))
nr={z['database_candidate_ids']:z['archived_report_id'] for z in rows('methodology/selection_records.csv') if z['archived_disposition']=='unretrieved'}
assert len(nr)==41 and len(initial)==135 and initial.keys()-nr.keys()==meta.keys()
assert all(initial[i]['archived_id']==v for i,v in nr.items())
assert all(z['historical_reason']==initial[i]['historical_reason'] and z['unretrieved_id']==initial[i]['worksheet'] for i,z in meta.items())
assert sum(not z['historical_reason'] for z in meta.values())==73
assert sum(not z['historical_reason'] and z['archived_abstract']=='no' for z in meta.values())==30
tri=index(rows('methodology/triage/triage_899.csv'),'candidate_id')
target=index(rows('methodology/priority24.csv'))
assert len(target)==24 and set(target)<=set(tri)
first=index(rows('methodology/screening_reassessment.csv'))
early=index(rows('methodology/early_exclusion_screen.csv'),'candidate_id')
assert len(early)==1160 and not meta.keys()&early.keys()
assert set(tri)=={r['candidate_id'] for r in rows('methodology/abstract_triage.csv')}-first.keys()
queue=[]
for i,row in tri.items():
    queue.append(dict(**{k:v for k,v in row.items()if k!='status'},title=early[i]['title'],status=target[i]['status'] if i in target else 'prioritized_only'))
dump('priority_queue',queue)
flow=[]
for g,part in [('early',first),('metadata',meta),('targeted',target)]:
    flow.append(dict(group=g,records=len(part),**{s:sum(r[f]==s for r in part.values()) for f,states in [('status',['include','exclude','unresolved','duplicate']),('source_type',['full_text','abstract','metadata'])]for s in states}))
    assert sum(flow[-1][k]for k in ('include','exclude','duplicate','unresolved'))==len(part)
dump('selection_stages',flow)
trace=index(rows('methodology/agent_trace.csv'))
papers=index(rows('methodology/baseline/expanded_papers.csv'))
assert len(papers)==204 and len(trace)==64
assert trace.keys()=={i for i,z in papers.items()if z['technical']=='yes' and '|' in z['active']}
for i,r in trace.items():
    p=papers[i]
    for k in ('active','common','action_tests','action_comparisons'):
        assert r['prior_'+k]==p[k], (i,k)
        p[k]=r[k]
    if p['common']=='yes':assert r['inputs']==r['active'] and r['action']
ref=[x for i,x in papers.items()if i.startswith('S')]
base=list(papers.values())
audit=rows('data/mechanism_audit.csv')
reviews=index(read('data/review_extraction.json'),'study_id')
for r in ref:
    levels=reviews[r['record']]['grounding_levels']
    for k,b in [('active',[4,5]),('tested',[5])]:
        assert as_set(r[k])=={code for code,v in cats.items() if levels[v] in b},r
comp=index(rows('data/component_contrasts.csv'),'study_id')
assert {(i,z['mechanism'])for i,z in comp.items()}=={(r['study_id'],r['mechanism'])for r in audit if r['test_type']=='comparison'}
def components(sr):
    ids={r['record'] for r in sr}
    c=set(comp)&ids
    return dict(papers=len(ids),compared=len(c),single=sum(comp[i]['level']=='narrow_change' for i in c),module=sum(comp[i]['level']=='module_change' for i in c),scope_unclear=sum(comp[i]['level']=='unclear' for i in c))
alltech=[z for z in ref if z['technical']=='yes' and z['active']!='-']
multi=[z for z in alltech if '|' in z['active']]
dump('reference_components',[dict(sample=k,**components(m))for k,m in [('technical_active',alltech),('technical_multiple',multi)]])
assert components(multi)['compared']==13 and components(multi)['single']==4
extends=[]
for name,ledger in [('metadata',meta),('targeted',target)]:
    for i,r in ledger.items():
        if r['status']!='include':continue
        assert i not in papers and r['citation'] and r['source_type']=='full_text' and r['locator'] and r['findings'],i
        z={k:yn(r['shared_action'] not in ('','-','?')) if k=='common' else r[k] for k in base[0]}
        z['group']=name
        extends.append(z)
assert len(extends)==29
assert len({r['citation'] for r in base+extends})==len(base)+len(extends)
for z in base+extends:
    u,t,a,v=[as_set(z[k]) for k in ['active','tested','action_tests','action_comparisons']]
    assert v<=a<=t<=u,z['record']
    if z['common']=='yes':assert z['technical']=='yes' and len(u)>=2
    else:assert not a
    assert z['learner']=='yes' or (z['delayed']!='yes' and z['learner_comparison']=='none')
# The 204-paper selection is retained only for an omission sensitivity check.
# This source slice also preserves the original 29-record IDs for form 8.
dump('provisional_papers',extends)
priority_versions=index(rows('methodology/priority_versions.csv'))
detailed=index(rows('data/papers.csv'),'study_id')
full=base+extends
assert len(index(full))==len(full)==233
assert set(detailed)=={x['record'] for x in ref} and len(ref)==168
source_rows=[]
for row in full:
    key=row['record']
    if key in detailed:
        source=detailed[key]
        assert source['bibkey']==row['citation']
        year=source['citation_year']
    else:
        source=first.get(key) or meta.get(key) or target[key]
        assert source['status']=='include' and source['citation']==row['citation']
        year=priority_versions[key]['cited_year'] if key in target else source['citation_year']
    assert 2019 <= int(year) <= 2026
    source_rows.append(dict(**row,cohort='detailed' if key in detailed else 'reassessed',
                            citation_year=year,title=source['title']))
dump('expanded_papers',source_rows)

def summary(name,rr):
    m=[z for z in rr if len(as_set(z['active']))>=2 and z['technical']=='yes']
    c=[z for z in m if z['common']=='yes']
    l=[z for z in rr if z['learner']=='yes']
    return dict(sample=name,papers=len(rr),**{k:sum(k in as_set(z['active']) for z in rr) for k in cats},
        active=sum(z['active']!='-' for z in rr),tested=sum(z['tested']!='-' for z in rr),
        technical=sum(z['technical']=='yes' for z in rr),multi=len(m),
        none_anywhere=sum(z['tested']=='-' for z in m),
        partial_anywhere=sum(z['tested']!='-' and as_set(z['active'])!=as_set(z['tested']) for z in m),
        complete_anywhere=sum(as_set(z['active'])==as_set(z['tested']) for z in m),
        decision=len(c),anywhere=sum(z['tested']!='-' for z in c),on_decision=sum(z['action_tests']!='-' for z in c),
        complete_decision=sum(as_set(z['action_tests'])==as_set(z['active']) for z in c),
        varied=sum(z['action_comparisons']!='-' for z in c),
        learner_input=sum('L' in z['active'] for z in c),learner_change=sum('L' in z['action_comparisons'] for z in c),
        scores=len(l),decision_and_scores=sum(z['learner']=='yes' for z in c),
        decision_test_and_scores=sum(z['learner']=='yes' and z['action_tests']!='-' for z in c),
        active_scores=sum(z['active']!='-' for z in l),delayed=sum(z['delayed']=='yes' for z in l),
        component=sum(z['learner_comparison'] in ('narrow','module') for z in l),
        single=sum(z['learner_comparison']=='narrow' for z in l),policy=sum(z['learner_comparison']!='none' for z in l))

new=[r for r in base if r['record'] not in detailed]
excluded_routes={x['report_id'] for x in rows('methodology/selection_records.csv')
                 if x['disposition']=='included' and x['selection_route'] in {'title_recheck','openalex'}}
assert len(excluded_routes)==24
groups=[('full',full),('reference',ref),('reassessed',new+extends),
        ('excluding_targeted_routes',[r for r in full if r['record'] not in excluded_routes]),
        ('sensitivity_204',base),('early',new),
        ('metadata',[r for r in extends if r['group']=='metadata']),
        ('targeted',[r for r in extends if r['group']=='targeted'])]
counts=[summary(k,g) for k,g in groups]
dump('expanded_counts',counts)
matrix=[]
for name,rr in groups:
    selected=[r for r in rr if r['common']=='yes']
    for k in cats:
        matrix.append(dict(sample=name,mechanism=cats[k],**{f:sum(k in r[f] for r in selected)
            for f in ('active','tested','action_tests','action_comparisons')}))
dump('expanded_inputs',matrix)
routes={r['report_id']:r['selection_route']for r in rows('methodology/selection_records.csv') if r['disposition']=='included'}
instr={r['record_id']for r in rows('methodology/instructional_scope.csv') if r['decision']=='retain'}
sets={'full':set(routes),'without_targeted':{i for i in routes if routes[i]not in {'title_recheck','openalex'}},'initial':{i for i in routes if routes[i]=='archived'},'instructional':instr}
coord={z['study_id']:z['multi_agent_coordination']['value'] for z in read('data/architecture_context.json')}
actions=[r for r in rows('methodology/baseline/input_actions.csv') if r['definition']=='survey']
for z in ref:
    if z['common']!='yes':continue
    i=z['record']
    for k,m in cats.items():
        if k not in z['active']:continue
        actions.append(dict(definition='actor',study_id=i,mechanism=m,selected_action=trace[i]['action'],active=1,test_anywhere=int(k in z['tested']),test_on_action=int(k in z['action_tests']),component_on_action=int(k in z['action_comparisons']),instructional=int(i in instr),coordination=coord[i]))
dump('input_actions',actions)
by=[];sensitivity=[]
for d in ('survey','actor'):
    sub=[z for z in actions if z['definition']==d]
    for m in cats.values():
        gr=[z for z in sub if z['mechanism']==m]
        by.append(dict(definition=d,mechanism=m,active=len(gr),tested_anywhere=sum(int(x['test_anywhere']) for x in gr),tested_on_action=sum(int(x['test_on_action']) for x in gr),component_on_action=sum(int(x['component_on_action'])for x in gr)))
    for lab,ids in sets.items():
        def count(f):return len({z['study_id']for z in sub if z['study_id']in ids and int(z[f])})
        sensitivity.append(dict(definition=d,selection=lab,n_sample=len(ids),all_inputs=count('active'),anywhere=count('test_anywhere'),action=count('test_on_action'),component_on_action=count('component_on_action')))
dump('input_coverage',by)
dump('input_sensitivity',sensitivity)
arch=[]
for value in sorted({coord[z['record']] for z in multi}):
    eligible=[r for r in multi if coord[r['record']]==value]
    s=summary('',eligible)
    arch.append(dict(coordination=value,multi=len(eligible),shared=s['decision'],tested=s['on_decision'],varied=s['varied'],untraced=len(eligible)-s['decision']))
dump('architecture_decisions',arch)
covered={z['record'] for z in read('methodology/author_source_check.json')['records']}
v=[]
for i,r in trace.items():
    v.append(dict(record=i,covered_on_form7=yn(i in covered),prior_common=r['prior_common'],common=r['common'],changed=yn(any(r[k]!=r['prior_'+k]for k in ('active','common','action_tests','action_comparisons'))),direct=yn(r['action_tests']!='-'),compared=yn(r['action_comparisons']!='-')))
# Form 8 is distinct from the original form 7 response set. Keep both
# source judgements, including "unclear", separate from binary table flags.
form8=read('methodology/assisted_source_check_41.json')
assert form8['form']==8 and form8['independent'] is False
decisions=index(form8['records'])
ext_ids={r['record'] for r in extends}
changed={r['record'] for r in v if r['changed']=='yes' and r['covered_on_form7']=='no'}
direct={r['record'] for r in v if r['direct']=='yes' and r['covered_on_form7']=='no'}
assert len(changed)==7 and len(direct)==5 and not changed & direct
assert set(decisions)==ext_ids | changed | direct and len(decisions)==41
assert not set(decisions) & covered
assert set(priority_versions)==ext_ids & set(target)
for i,entry in decisions.items():
    assert all(entry[k] is True for k in ('full_text_check_reported','complete','suggestion_viewed','suggestion_applied')),i
    assert entry['changed_from_suggestion'] is False and entry['locator'] and entry['source'].startswith('https://'),i
    if i in ext_ids:
        r=meta[i] if i in meta else target[i]
        version=r if i in meta else priority_versions[i]
        assert 'form 8' in version['assessment'],i
        assert entry['route']==('metadata' if i in meta else 'targeted'),i
        assert entry['group']=='eligibility' and r['status']=='include',i
        action=r['shared_action']
        expected=dict(eligibility=r['status'],active=r['active'],
                      common='unclear' if action=='?' else yn(action not in ('','-')),
                      test=r['action_tests'],comparison=r['action_comparisons'],
                      learner=r['learner'],delayed=r['delayed'],contrast=r['learner_comparison'])
        if expected['common']=='yes':
            expected['action']=action
    else:
        r=trace[i]
        assert entry['group']==('changes' if i in changed else 'tests'),i
        assert 'form 8' in r['review_basis'] and entry['locator']==r['locator'],i
        expected=dict(active=r['active'],common=r['common'],action=r['actor']+' - '+r['action'],
                      inputs=r['inputs'],test=r['action_tests'],comparison=r['action_comparisons'])
    assert entry['decisions']==expected,(i,entry['decisions'],expected)
assert {i for i in ext_ids if decisions[i]['decisions']['common']=='unclear'}=={'R00839','R01181'}
# The first 64 rows have a previous decision code. The other ten were
# assessed on form 8 without an earlier classification to compare.
for r in extends:
    if r['technical']!='yes' or len(as_set(r['active']))<2:
        continue
    i=r['record']
    v.append(dict(record=i,covered_on_form7=yn(i in covered),prior_common='',common=r['common'],
                  changed='',direct=yn(r['action_tests']!='-'),compared=yn(r['action_comparisons']!='-')))
assert set(index(v))=={r['record'] for r in full if r['technical']=='yes' and len(as_set(r['active']))>=2}
for row in v:
    row['covered_on_form8']=yn(row['record'] in decisions)
    row['covered_on_form7_or_8']=yn(row['record'] in covered or row['record'] in decisions)
dump('verification_scope',v)
for field in ('covered_on_form7','covered_on_form8','covered_on_form7_or_8'):
    subset=[r for r in v if r[field]=='yes']
    print(field,len(subset),'of',len(v),'traced papers')
    for k in ('common','direct','compared','changed'):
        print(k,sum(r[k]=='yes' for r in subset),'of',sum(r[k]=='yes' for r in v))
joint=[r for r in v if r['covered_on_form7_or_8']=='yes']
assert len(joint)==41 and [sum(r[k]=='yes' for r in joint) for k in ('common','direct','compared','changed')]==[30,14,4,7]
main=counts[0]
assert [main[k] for k in ('papers','technical','multi','decision','on_decision','complete_decision','varied')]==[233,150,74,46,14,2,4]
assert [main[k] for k in ('scores','delayed','component','single','policy','decision_and_scores','decision_test_and_scores')]==[57,5,3,1,12,10,2]
assert {r['record'] for r in full if r['learner']=='yes' and r['action_tests']!='-'}=={'R00305','R00622'}
assert {r['record'] for r in full if r['action_comparisons']!='-' and r['learner_comparison'] in ('narrow','module')}==set()
flow_counts=selection_counts(root/'data', write=args.write)
assert flow_counts['total']==main['papers']
print("Figure 1: {} selected, {} assessed, {} included from original collection, {} additional, {} total".format(
    flow_counts['selected'], flow_counts['assessed'], flow_counts['counts']['included'],
    flow_counts['new_oa'] + flow_counts['known'], flow_counts['total']))
print('All reconciled tables verified.')
