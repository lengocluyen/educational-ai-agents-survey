# Reproduce the archived screening and assisted forms before tracing agent inputs.
"""Reproduce the two matched action analyses. Run from any working directory.
Use --write only when regenerating the distributed tables from the coding files.
"""
import argparse, csv, json
from pathlib import Path
from collections import Counter

root = Path(__file__).resolve().parents[1]
def rows(name):
    with (root/name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

def reconcile(name, items):
    target = root / "methodology" / "baseline" / (name+".csv")
    if args.write:
        with target.open("w",encoding="utf-8-sig",newline="") as stream:
            out=csv.DictWriter(stream,fieldnames=items[0])
            out.writeheader()
            out.writerows(items)
    actual=rows(target)
    expected=[{k:str(v) for k,v in x.items()} for x in items]
    if actual!=expected:
        raise ValueError(f"{target.name} differs from the calculated data")
    print(target.name,len(actual),"rows match")

p=argparse.ArgumentParser(description=__doc__)
p.add_argument("--write",action="store_true")
args=p.parse_args()
roles={r["study_id"]:r for r in rows("data/action_roles.csv")}
rules={r['study_id']:r for r in rows('methodology/action_adjudication.csv')}
measures=rows("data/action_tests.csv")
routes={r["report_id"]:r["selection_route"] for r in rows("methodology/selection_records.csv") if r["disposition"]=="included"}
instruction={r["record_id"] for r in rows("methodology/instructional_scope.csv") if r["decision"]=="retain"}
groups={"full":set(routes),"without_targeted":{i for i in routes if routes[i] not in {"title_recheck","openalex"}},
        "initial":{i for i in routes if routes[i]=="archived"},"instructional":instruction}
assert [len(g) for g in groups.values()]==[168,144,133,157]
assert {i for i in roles if roles[i]["output_only_categories"]}=={"S089","S168"}
base={i for i in roles if not roles[i]["output_only_categories"]}
eligible={i for i in base if rules.get(i,{}).get("all_inputs")!="no"}
assert base-eligible=={"S008"}
cats=["document_retrieval","knowledge_graph","ontology_semantic_web","learner_model","competency_outcome"]
inputs={(i,k) for i in base for k in roles[i]["input_categories"].split("|")}
def pair(row):
    return row["study_id"],row["mechanism"]
def subset(items,ids):
    return {(i,k) for i,k in items if i in ids}
def unique(items):
    return {i for i,k in items}
def numbers(groups):
    return [len(unique(g)) for g in groups]
def categories(items,k):
    return {(i,c) for i,c in items if c==k}
anywhere={pair(t) for t in measures if t["study_id"] in base}
action={pair(t) for t in measures if t["study_id"] in base and t["relation"]=="same_action"}
compare={pair(t) for t in measures if pair(t) in action and t["relation"]=="same_action" and t["measure_type"]=="comparison"}
assert compare <= action <= anywhere <= inputs
relinked={(i,r["move_to_action"]) for i,r in rules.items() if r["move_to_action"]}
assert relinked=={("S086","document_retrieval")} and relinked <= anywhere-action
module={i for i,v in rules.items() if v["mixed_stage"]=="yes"}
assert module=={"S038","S080"}
fit={i for i,r in rules.items() if r["explicit_profile_fit"]=="yes"}
assert fit=={"S024","S038","S126"} and fit<=eligible
reviews=json.loads((root/"methodology/assisted_action_review.json").read_text(encoding="utf-8-sig"))
assisted={(r["study_id"],m["category"]) for r in reviews for m in r["measures"] if m["relation"]=="same_action" and r["study_id"] in base}
assert unique(assisted)==unique(action)
alternatives=rows("data/answer_generation.csv")
qa={r["study_id"] for r in alternatives}
assert len(qa)==4
answer={(i,c) for i,c in action if i not in qa}|{pair(r) for r in alternatives if r["alternative_relation"]=="same_action"}
assert answer-action=={("S135","knowledge_graph"),("S145","document_retrieval")} and action<=answer
arch={r["study_id"]:r["multi_agent_coordination"]["value"] for r in json.loads((root/"data/architecture_context.json").read_text(encoding="utf-8-sig"))}
assert Counter(arch.values())==Counter(yes=88,no=9,unclear=11,not_documented=60)
downstream={(i,r["downstream_in_actor"]) for i,r in rules.items() if r["downstream_in_actor"]}
assert downstream=={("S031","learner_model")} and downstream<=compare
joint={(i,k) for i,r in rules.items() if r["joint_signals"] for k in r["joint_signals"].split("|")}
assert joint=={("S134","learner_model"),("S134","competency_outcome")} and joint<=inputs-action
# Keep the original survey and the sixth form unchanged. For the decision
# analysis, use the seventh form wherever a full-text answer is available.
from check_author_source import reference, actor_sets, cats as codes
assert set(reference)<=base
revised=(action|relinked)-downstream
revised_cmp=compare-downstream
for i,r in reference.items():
    common,act,tests,selected,changed=actor_sets(i,True)
    assert subset(inputs,{i})=={(i,codes[k]) for k in act}
    assert subset(anywhere,{i})=={(i,codes[k]) for k in tests}
    if not common:
        eligible.discard(i)
    revised=subset(revised,base-{i})|{(i,codes[k]) for k in selected}
    revised_cmp=subset(revised_cmp,base-{i})|{(i,codes[k]) for k in changed}
    fit.discard(i)
    if common and any(t["category"]=="L" and t["test"]=="fit" and t["link"]=="same_action" for t in r["measures"]):
        fit.add(i)
assert base-eligible=={"S008","S126"} and fit=={"S024"}
assert unique(revised)-(unique(action))=={"S086","S127"}
assert unique(action)-unique(revised)=={"S008","S031","S038","S126"}
assert revised_cmp<=revised
details=[]; by_input=[]; samples=[]
for model,ids,selected in [("survey",base,action),("actor",eligible,revised)]:
    ins,anyt,sel,cmp=[subset(s,ids) for s in (inputs,anywhere,selected,compare)]
    if model=="actor":
        cmp=revised_cmp
        assert unique(cmp)=={"S032","S134"}
        assert unique(sel|joint)==unique(sel)
    assert cmp <= sel <= anyt <= ins
    print(model,"pairs",list(map(len,[ins,anyt,sel,cmp])),"papers",numbers([ins,anyt,sel,cmp]))
    print("coordination",Counter(arch[i] for i in ids),"component comparisons",sorted(unique(cmp)))
    assert all(arch[i]=="yes" for i in unique(cmp))
    profile_fit=assisted if model=="survey" else sel|{(i,"learner_model") for i in fit}
    for i,k in sorted(ins):
        details.append(dict(definition=model,study_id=i,mechanism=k,
            selected_action=reference[i]["action"] if model=="actor" and i in reference else rules[i]["action"] if model=="actor" and i in rules and rules[i]["action"] else roles[i]["action"],
            active=1,test_anywhere=int((i,k) in anyt),test_on_action=int((i,k) in sel),
            component_on_action=int((i,k) in cmp),instructional=int(i in instruction),coordination=arch[i]))
    for k in cats:
        series=[categories(z,k) for z in [ins,anyt,sel,cmp]]
        by_input.append(dict(definition=model,mechanism=k,active=len(series[0]),tested_anywhere=len(series[1]),
                             tested_on_action=len(series[2]),component_on_action=len(series[3])))
    for label,pool in groups.items():
        total,at_least,on_action,components=numbers([subset(g,pool) for g in [ins,anyt,sel,cmp]])
        all_tested=len((ids&pool)-unique(ins-sel))
        # The revision stage in GenMentor follows the outline. The HPO
        # briefing changes the judgment being assessed.
        stages=module if model=="survey" else module-{"S038"}
        more=unique(subset(cmp,pool))|(stages&pool&ids)
        no_goal=sel-{("S038","competency_outcome")}
        alt=subset(sel,ids-qa)|subset(answer,ids&qa)
        learner_count,strict,fit_count=numbers([subset(categories(z,"learner_model"),pool) for z in (ins,sel,profile_fit)])
        samples.append(dict(definition=model,selection=label,n_sample=len(pool),all_inputs=total,anywhere=at_least,
             action=on_action,all_on_action=all_tested,component_on_action=components,
             extended_stage_on_action=len(more),choose_answer=len(unique(alt)&pool&ids),
             omit_overall_goal=len(unique(no_goal)&pool&ids),learner_input=learner_count,
             learner_test=strict,learner_including_fit=fit_count))
        print(label,total,at_least,on_action,components,"learner",learner_count,strict,fit_count)
    assert (ids-unique(ins-sel))=={"S032"}
    assert (ids-unique(ins-profile_fit))=={"S032","S024"}
assert len(details)==191
reconcile("input_actions",details)
reconcile("input_coverage",by_input)
reconcile("input_sensitivity",samples)
early={r["candidate_id"]:r for r in rows("methodology/early_exclusion_screen.csv")}
cases=rows("methodology/eligibility_cases.csv")
assert len(early)==1160 and len(cases)==6 and len({r["doi"] for r in cases})==6
assert sum(r["human_scored_learning_result"]=="Yes" for r in cases)==3
for r in cases:
    record=early["R"+r["screening_rank"].zfill(5)]
    assert r["evidence_level"]=="Full text" and "Meets" in r["eligibility_on_reassessment"]
    assert r["original_decision"]=="exclude" and r["original_exclusion_reason"]==record["historical_reason"]
    assert not record["paper_match"]
print("Six distinct supplementary cases matched to the historical screen.")

# Cross-check the architectural descriptions and the scope of component changes.
descriptions=json.loads((root/"data/architecture_context.json").read_text(encoding="utf-8-sig"))
def documented(feature):
    return {r['study_id'] for r in descriptions if r[feature]['value']=='yes'}
coordinated=documented('multi_agent_coordination')
planning=documented('planning')
state=documented('learner_state')
assert [len(x) for x in (coordinated, coordinated&planning, coordinated&planning&state)]==[88,41,28]
components={r["study_id"]:r for r in rows("methodology/baseline/component_contrasts.csv")}
assert len(components)==16 and set(components).isdisjoint(module)
assert {components[i]["level"] for i in unique(revised_cmp)}=={"module_change"}
assert len(coordinated&eligible)==20
print("Architecture and change types match.")
