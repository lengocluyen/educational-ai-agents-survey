"""Recompute abstract triage from signal flags or original records. No excerpts are copied."""
import argparse
import csv
import re
import unicodedata
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
OUTSTANDING = {"other", "mechanism_or_system_only", "education_plus_cue"}
RULES = {
    "education":r"education\w*|learners?|students?|classrooms?|pupils?|pedagog\w*|teachers?|teaching|tutor\w*|\w+tutor|instructional|instructors?|school\w*|universit\w*|courses?|curricul\w*",
    "system":r"agent\w*|multiagent\w*|tutor\w*|\w+tutor|chatbots?|assistants?|intelligent system\w*|recommender\w*|intelligent|llms?|language models?|chatgpt|artificial intelligence|ai|automated|automatic\w*|algorithm\w*|adaptive system\w*",
    "retrieval":r"retriev\w*|rag|document search|semantic search|vector search|course materials?|learning resources?",
    "graph":r"graphs?|concept maps?|knowledge maps?|prerequisites?|knowledge networks?",
    "ontology":r"ontolog\w*|taxonom\w*|linked data|semantic web",
    "learner":r"(?:student|learner|user|pupil|learning) s? ?(?:model\w*|profil\w*|state\w*|histor\w*|progress\w*|preference\w*|level\w*|performance\w*|response\w*|characteristics?|needs?|behavior\w*|behaviour\w*|abilit\w*|style\w*)|knowledge trac\w*|mastery|misconceptions?|prior knowledge|knowledge level\w*|diagnos\w*|learning style\w*|individual needs?|learning progress",
    "criteria":r"rubrics?|criteria|criteri\w+|curricul\w*|competenc\w*|objectives?|learning (?:goals?|outcomes?)|skills?|standards?",
    "action":r"adapt(?:s|ive|ing|ation|ed|ivity)?|personali[sz]\w*|tailor\w*|individuali[sz]\w*|recommen\w*|feedback|scaffold\w*|hints?|guidance|learning path\w*|sequenc\w*|select\w*|rout\w*|generat\w*|rank\w*|assess\w*|grad(?:e|ing|es|ed)|scor\w*|answer\w*|planning|alert\w*|interven\w*|explain\w*",
    "review":r"systematic (?:literature )?review|scoping review|survey of|bibliometric\w*|literature review|meta analysis|mapping review|this review|this survey",
}
REGEXES = {k:re.compile(r"\b(?:"+v+r")\b") for k,v in RULES.items()}
MECHANISMS = ("retrieval","graph","ontology","learner","criteria")

def signals(text):
    text = unicodedata.normalize("NFKC", text).casefold().strip()
    if not text:
        return {k:"" for k in (*RULES,"same_sentence")}
    sentences = [re.sub(r"[\W_]+"," ",s) for s in re.split(r"[.!?;\n]+",text)]
    hits = [{k for k,r in REGEXES.items() if r.search(s)} for s in sentences]
    out = {k:str(int(any(k in h for h in hits))) for k in RULES}
    out["same_sentence"] = str(int(any("action" in h and h.intersection(MECHANISMS) for h in hits)))
    return out

def priority(r):
    if r["education"]=="":
        return "missing"
    context = r["education"]==r["system"]==r["action"]=="1"
    if context and any(r[m]=="1" for m in MECHANISMS):
        if r["review"]=="1":
            return "review_terms"
        return "same_sentence" if r["same_sentence"]=="1" else "across_sentences"
    if context:
        return "context_only"
    return "other"

def read(file):
    with file.open(encoding="utf-8-sig",newline="") as src:
        return list(csv.DictReader(src))

def sources(root):
    return {f"R{int(r['rank']):05d}":r["abstract"] for file in (
        "synthesis/excluded_papers.csv","combined_results/deprioritized_screening_queue_reviewed.csv"
    ) for r in read(root/"data"/file) if r["screening_decision"]=="exclude"}

def extract(early, raw):
    for r in early:
        if r["queue"] in OUTSTANDING:
            rid = r["candidate_id"]
            codes = signals(raw[rid])
            yield dict(candidate_id=rid, **codes, priority_group=priority(codes))

def check(methodology, archive):
    early = read(methodology/"early_exclusion_screen.csv")
    screened = {r["candidate_id"]:r for r in early if r["queue"] in OUTSTANDING}
    data = read(methodology/"abstract_triage.csv")
    if len(screened) != 1034 or list(screened) != [r["candidate_id"] for r in data]:
        raise ValueError("Check outstanding candidate IDs")
    for row in data:
        source = screened[row["candidate_id"]]
        allowed = {"0","1"} if source["abstract_available"]=="yes" else {""}
        if any(row[k] not in allowed for k in (*RULES,"same_sentence")):
            raise ValueError(row["candidate_id"])
        if row["priority_group"] != priority(row):
            raise ValueError(row["candidate_id"])
        if row["same_sentence"]=="1" and (row["action"]!="1" or not any(row[k]=="1" for k in MECHANISMS)):
            raise ValueError(row["candidate_id"])
    if archive and data != list(extract(early,sources(archive))):
        raise ValueError("Archived abstract signals differ from distributed data")
    print("Abstract triage", Counter(r["priority_group"] for r in data))
    print("First priority by title queue", Counter(screened[r["candidate_id"]]["queue"] for r in data if r["priority_group"]=="same_sentence"))

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive",type=Path, help="Local screening archive root for checking original metadata")
    args=parser.parse_args()
    check(BASE/"methodology",args.archive)
