# Reproduce the archived screening and assisted forms before tracing agent inputs.
"""Validate the seventh form and reproduce its decision-level classifications."""
from pathlib import Path
import csv
import json

root = Path(__file__).resolve().parents[1]
cats = dict(R="document_retrieval", G="knowledge_graph", O="ontology_semantic_web",
            L="learner_model", C="competency_outcome")
def table(name):
    with (root/name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

form = json.loads((root/"methodology/author_source_check.json").read_text(encoding="utf-8"))
answers = {r["record"]:r["answer"] for r in form["records"]}
assert form["independent"] is False and len(answers)==len(form["records"])==36
full = {i:r for i,r in answers.items() if r["access"]=="full"}
reference = {i:r for i,r in full.items() if i.startswith("S")}
additions = {i:r for i,r in full.items() if i.startswith("R")}
partial = set(answers)-set(full)
assert (len(reference),len(additions),len(partial))==(15,11,10)

def classify(r):
    # Active in the system and available at one decision are different conditions.
    roles=r["roles"]
    active={k for k,v in roles.items() if v["role"]!="inactive"}
    prior={k for k,v in roles.items() if v["role"] in ("input","both")}
    tested={k for k,v in roles.items() if v["test"]=="yes"}
    assert set(roles)==set(cats) and tested<=active
    assert (r["step"]=="shared") == (len(active)>1 and active==prior)
    assert (r["step"]=="single") == (len(active)==1)
    assert all(m["category"] in active and m["location"] and m["measure"] for m in r["measures"])
    qualifying=[m for m in r["measures"] if m["link"]=="same_action"
                and m["category"] in tested and m["test"]!="fit" and m["change"] not in ("joint","policy")]
    selected={m["category"] for m in qualifying}
    varied={m["category"] for m in qualifying if m["test"]=="comparison" and m["change"] in ("isolated","module","unclear")}
    assert varied<=selected<=tested
    return active,tested,selected,varied

def actor_sets(i,technical):
    r=full[i]
    active,tested,selected,varied=classify(r)
    common=technical and r['step']=='shared'
    return common,active,tested,selected if common else set(),varied if common else set()

def names(keys):
    return "|".join(k for k in cats if k in keys) or "-"

def verify():
    ledger={r["record"]:r for r in table("methodology/screening_reassessment.csv")}
    papers={r["record"]:r for r in table("methodology/baseline/expanded_papers.csv")}
    assert len(papers)==204 and partial.isdisjoint(papers)
    assert partial=={i for i,r in ledger.items() if r["status"]=="unresolved"}
    assert all(ledger[i]["status"]=="include" for i in additions)
    assert sum(len(r["measures"]) for r in full.values())==43
    for rec in form["records"]:
        i=rec["record"]
        r=answers[i]
        assert r["confirmed"] and r["used"] and r["where"].strip() and r["reason"].strip()
        if i in partial:
            assert rec["scope"]=="access" and r["decision"]=="unresolved" and r["access"]=="partial"
            assert ledger[i]["source_type"]=="abstract"
            continue
        assert rec["scope"]=="focus" and r["decision"]=="include" and len(rec["worksheet_pdf_sha256"])==64
        p=papers[i]
        common,*sets=actor_sets(i,p["technical"]=="yes")
        assert common==(p["common"]=="yes"),i
        for key,vals in zip(["active","tested","action_tests","action_comparisons"],sets):
            assert p[key]==names(vals),(i,key,p[key],vals)
    eligible={i for i in papers if papers[i]["common"]=="yes"}
    learners={i for i in papers if papers[i]["learner"]=="yes"}
    assert len(eligible)==len(learners)==43 and len(eligible&learners)==8
    # Appendix B. Keep the principal survey tests separate from additional
    # comparisons. The illustrated run in S031 supplies no numerical contrast.
    multi={i for i,p in papers.items() if i.startswith("S") and p["technical"]=="yes" and "|" in p["active"]}
    principal={z["study_id"]:z["level"] for z in table("methodology/baseline/component_contrasts.csv") if z["study_id"] in multi}
    narrow={i for i,level in principal.items() if level=="narrow_change"}
    extra={i for i,r in reference.items() if any(m["test"]=="comparison" for m in r["measures"])}
    measured={i for i,r in reference.items() if any(m["change"]=="isolated" for m in r["measures"])}-{"S031"}
    assert len(multi)==54 and len(principal)==12 and extra-set(principal)=={"S038"}
    assert narrow=={"S011","S156"} and measured-narrow=={"S038","S134"}
    assert len(extra|set(principal))==13 and len(narrow|measured)==4
    tested={i for i in eligible if papers[i]["action_tests"]!="-"}
    strict={i for i in tested if i.startswith("S")}
    assert len(strict)==11 and len(strict-{"S127"})==10 and len(tested)==13
    assert {i for i in tested if papers[i]["action_tests"]==papers[i]["active"]}=={"S032"}
    assert {i for i in eligible if papers[i]["action_comparisons"]!="-"}=={"S032","S134","R00622"}
    assert {i for i in learners if papers[i]["learner_comparison"] in ("narrow","module")}=={"S144","R00504"}
    assert tested & learners=={"R00622"}
    assert {i for i in partial if ledger[i]["group"]!="same_sentence"}=={"R00806","R00837"}
    print("Alternative action in S127:",len(strict-{"S127"}),"of",len({i for i in eligible if i.startswith("S")}))
    print("Including extra measured contrasts:",len(extra|set(principal)),len(narrow|measured),"of",len(multi))
    for group in (reference,additions):
        print(len(group),"full texts,",len(eligible & group.keys()),"in the decision analysis")
    print("43 measure records. Ten partial-access cases remain unresolved.")
    print("43 decision papers and 43 learner papers overlap in",len(eligible&learners),"papers.")
if __name__=="__main__":
    verify()
