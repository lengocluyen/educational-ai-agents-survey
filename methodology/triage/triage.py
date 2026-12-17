"""Reproduce the 899-record queue from public binary signals. Python 3.9+."""
import argparse
import hashlib
from collections import Counter
import csv
from pathlib import Path
import re
import unicodedata

HERE = Path(__file__).resolve().parent
RULES = dict(
    context=r"educat\w*|teach\w*|instruct\w*|classrooms?|pupils?|learners?|students?|tutor\w*|training|practice|pedagog\w*|scaffolds?|scaffolding|learning|lessons?|courses?|curricul\w*|trainees?|study skills",
    actor=r"\w*tutor\w*|chatbots?|agents?|intelligent tutoring systems?|adaptive (?:feedback|learning|system\w*)|llms?|language models?|gpt\w*|chatgpt|algorithms?|recommenders?|ai|artificial intelligence|bayesian network\w*|reinforcement learning|automated",
    choice=r"adapt\w*|recommen\w*|personali[sz]\w*|scaffol\w*|feedback|hints?|guidance|tailor\w*|interven\w*|adjust\w*|suggest\w*|follow up|tutor\w*|select\w*|learning paths?|corrective|assess\w*|generat\w*|question answering|dialog\w*|coaching|learning materials?",
    condition=r"based on|depend\w* on|accord\w* to|trigger\w*|in response|informed by|guided by|in real time|real time|dynamically|context\w* (?:aware|relevant)|using (?:a |an )?(?:bayesian|fuzzy|reinforcement)",
    state=r"error\w*|mastery|answers?|responses?|difficult\w*|misconceptions?|prior knowledge|abilit\w*|progress|knowledge gaps?|competenc\w*|rubrics?|criteria|profiles?|knowledge levels?|learner\w* (?:models?|state\w*|needs?)|intent\w*|retriev\w*|goals?|performance|behavio\w*|emotions?|affective|context\w*|state\w*|trace\w*|inputs?|queries|question\w*",
    synthesis=r"meta analysis|systematic (?:literature )?review|literature review|scoping review|bibliomet\w*|review of|survey of|a survey|research trends|systematic mapping|narrative review|meta analytic",
)
PATTERNS = {k:re.compile(r"\b(?:"+v+r")\b") for k,v in RULES.items()}

def read(file):
    with file.open(encoding="utf-8-sig",newline="") as src:
        return list(csv.DictReader(src))

def write(file, rows):
    with file.open("w",encoding="utf-8",newline="") as dst:
        out=csv.DictWriter(dst,fieldnames=list(rows[0]),lineterminator="\n")
        out.writeheader()
        out.writerows(rows)

def hits(value):
    norm = re.sub(r"[\W_]+"," ",unicodedata.normalize("NFKC",value).casefold())
    return {k for k,rx in PATTERNS.items() if rx.search(norm)}

def extract(rid,title,abstract):
    title_hits=hits(title)
    parts=[hits(segment) for segment in re.split(r"[.!?;\n]+",abstract)]
    abstract_hits=set().union(*parts)
    combined=title_hits | abstract_hits
    # The title is a separate segment. It is also available for sparse records.
    local=any({"state","choice","condition"} <= h for h in [title_hits]+parts)
    return dict(candidate_id=rid,**{k:str(int(k in combined)) for k in RULES},
                local_link=str(int(local)),title_action=str(int({"actor","choice"}<=title_hits)),
                synthesis_title=str(int("synthesis" in title_hits)),
                abstract_words=str(len(abstract.split())))

def priority(row):
    yes={k for k,v in row.items() if v=="1"}
    core={"context","actor","choice"}<=yes
    if "synthesis_title" in yes:
        return "D","Title signals a synthesis"
    if core and "local_link" in yes:
        return "A","Context and actor with state, choice and condition in one segment"
    if core and "title_action" in yes:
        return "B","Title names actor and possible action in an educational context"
    if core or ("context" in yes and ("local_link" in yes or {"state","choice"}<=yes)):
        return "C","Partial or dispersed evidence of an educational action"
    return "D","Limited evidence of an educational action in available text"

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package",type=Path,default=HERE.parent,help="Directory containing methodology/")
    parser.add_argument("--files",type=Path,default=HERE,help="Directory containing the two triage CSV files")
    parser.add_argument("--archive",type=Path,help="Optional root containing original data/ files")
    parser.add_argument("--emit",action="store_true",help="Rebuild the two CSV files from private data")
    args=parser.parse_args()
    m=args.package/"methodology"
    early={r["candidate_id"]:r for r in read(m/"early_exclusion_screen.csv")}
    # Reconstruct the frozen first-stage strata, even if a later ledger gains new rows.
    hashes=lambda i: hashlib.sha256(("KAIS-AGE-2026-12-16|"+i).encode("utf-8")).hexdigest()
    initial={r["candidate_id"]:r["priority_group"] for r in read(m/"abstract_triage.csv")}
    strata={}
    for i,group in initial.items():
        key="missing_"+early[i]["queue"] if group=="missing" else group
        strata.setdefault(key,[]).append(i)
    seen=set(strata.pop("same_sentence"))
    if len(seen)!=65 or len(strata)!=7:
        raise ValueError("Check first-stage priority groups")
    for ids in strata.values():
        seen.update(sorted(ids,key=hashes)[:10])
    cohort={i:g for i,g in initial.items() if i not in seen}
    if len(cohort)!=899 or set(cohort)&seen:
        raise ValueError("Expected the 899 identifiers outside the initial reassessment")
    f=args.files/"triage_signals.csv"
    p=args.files/"triage_899.csv"
    if args.emit and not args.archive:
        parser.error("--emit requires --archive")
    if args.archive:
        raw={f"R{int(r['rank']):05d}":r["abstract"] for file in (
            "synthesis/excluded_papers.csv","combined_results/deprioritized_screening_queue_reviewed.csv"
        ) for r in read(args.archive/"data"/file) if r["screening_decision"]=="exclude"}
        regenerated=[extract(i,early[i]["title"],raw[i]) for i in sorted(cohort)]
        if args.emit:
            write(f,regenerated)
        if read(f)!=regenerated:
            raise ValueError("Archive does not reproduce the signals")
    flags=read(f)
    if [r["candidate_id"] for r in flags]!=sorted(cohort):
        raise ValueError("Unexpected or duplicate identifier")
    result=[]
    for r in flags:
        rid=r["candidate_id"]
        item=early[rid]
        if (int(r["abstract_words"])>0)!=(item["abstract_available"]=="yes"):
            raise ValueError(rid)
        band,reason=priority(r)
        group=cohort[rid] if cohort[rid]!="missing" else "missing_"+item["queue"]
        result.append(dict(candidate_id=rid,group=group,year=item["year"],doi=item["doi"],
                           original_decision="exclude",original_reason=item["historical_reason"],
                           abstract_available=item["abstract_available"],priority=band,signal_basis=reason,
                           status="prioritized_only"))
    result.sort(key=lambda r:(r["priority"],r["candidate_id"]))
    if args.emit: write(p,result)
    if read(p)!=result: raise ValueError("Priority queue mismatch")
    print("Queue reproduced",len(result),Counter(r["priority"] for r in result))
    print("Archived abstracts",Counter(r["abstract_available"] for r in result))

if __name__=="__main__":
    main()
