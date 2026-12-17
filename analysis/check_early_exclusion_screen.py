"""Reproduce the title triage of archived early exclusions. Python standard library only."""
import argparse
import csv
import re
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
FILE = "early_exclusion_screen.csv"
SOURCE_CASES = {"R00127","R00128","R00133","R00236","R00238","R00453"}
PATTERNS = {
    "retrieval": r"retriev\w*|rag\w*|graphrag|document search|semantic search|vector search|course materials?|resource selection",
    "graph": r"graphs?|concept maps?|knowledge maps?|prerequisites?|knowledge networks?",
    "ontology": r"ontolog\w*|taxonom\w*|linked data|semantic web",
    "learner": r"(?:student|learner|user|pupil|learning) (?:model\w*|profil\w*|state\w*|histor\w*|progress\w*|preference\w*)|knowledge trac\w*|mastery|metacogniti\w*|misconceptions?|prior knowledge|diagnos\w*",
    "criteria": r"rubrics?|criteria|criteri\w+|curricul\w*|competenc\w*|objectives?|learning (?:goals?|outcomes?)|skills?|standards?",
    "education": r"educat\w*|student\w*|learner\w*|classrooms?|pupils?|pedagog\w*|teacher\w*|teaching|tutor\w*|\w+tutor|instruction\w*|instructors?|school\w*|universit\w*|colleges?|courses?|moocs?|curricul\w*|quizz?\w*|worksheets?|exams?|homework|lesson\w*|learning|training|didactic\w*|assess\w*|grading|self management",
    "action": r"adapt\w*|personali[sz]\w*|tailor\w*|individuali[sz]\w*|recommen\w*|feedback|scaffold\w*|hints?|guidance|path\w*|sequenc\w*|select\w*|rout\w*|generat\w*|rank\w*|assess\w*|grad\w*|scor\w*|answer\w*|planning|predict\w*|support\w*|evaluat\w*|alert\w*|interven\w*|design\w*|explain\w*",
    "system": r"agent\w*|multiagent\w*|tutor\w*|\w+tutor|chatbots?|assistants?|advisors?|mentors?|coach\w*|companion\w*|recommen\w*|robot\w*|conversational|dialog\w*|intelligent system\w*",
}
REGEXES = {key: re.compile(r"\b(?:" + pat + r")\b") for key,pat in PATTERNS.items()}

def normalize(x):
    return unicodedata.normalize("NFKC", x).casefold()

def classify(title):
    txt = re.sub(r"[^\w]+|_", " ", normalize(title))
    cue = {key: m.group() if (m := pattern.search(txt)) else "" for key, pattern in REGEXES.items()}
    mech = any(cue[k] for k in ("retrieval","graph","ontology","learner","criteria"))
    if cue["education"] and (mech or cue["system"] or cue["action"]):
        band = "education_plus_cue"
    elif mech or cue["system"]:
        band = "mechanism_or_system_only"
    else:
        band = "other"
    return dict(**cue, title_band=band)

def read(path):
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))

def keys(row, doi_field="doi"):
    title = re.sub(r"[\W_]+","",normalize(row["title"]))
    doi = re.sub(r"^(?:https?://(?:dx\.)?doi.org/|doi:\s*)","",normalize(row[doi_field]).strip())
    return [(f,v) for f,v in (("title",title), ("doi",doi)) if v]

def metadata(package):
    papers = read(package/"data/papers.csv")
    method = package/"methodology"
    rechecks = {r["candidate_id"]:r for r in read(method/"title_recheck.csv") if r["archived_stage"] == "initial_exclusion"}
    indexed = defaultdict(set)
    for name, key, doi, records in [
        ("paper","study_id","doi",papers),
        ("selection","report_id","selection_doi",read(method/"selection_records.csv")),
        ("openalex","openalex_key","doi",read(method/"openalex_screening.csv")),
        ("coverage","position","doi",read(method/"coverage_screen.csv")),
    ]:
        for record in records:
            for field in keys(record,doi):
                indexed[field].add((name,record[key]))
    return papers, rechecks, indexed

def derive(row, rechecks, indexed):
    rid = row["candidate_id"]
    matched = defaultdict(set)
    for key in keys(row):
        for name, ident in indexed.get(key, ()):
            matched[name].add(ident)
    history = rechecks.get(rid,{})
    links = {f"{name}_match":"|".join(sorted(matched[name])) for name in ("paper","selection","openalex","coverage")}
    year = row["year"]
    interval = "unknown" if not year else ("outside" if not 2019 <= int(year) <= 2026 else "check_month" if year=="2026" else "within")
    cues = classify(row["title"])
    queue = ("source_case" if rid in SOURCE_CASES else
             "previous_title_recheck" if history else
             "existing_paper_match" if links["paper_match"] else
             "other_selection_match" if links["selection_match"] else
             "outside_year_band" if interval=="outside" else
             cues["title_band"])
    return dict(**row, year_band=interval, title_recheck=history.get("decision",""),
                recheck_link=history.get("report_id",""), **links, **cues, queue=queue)

def title_key(r):
    return re.sub(r"[^\w]+|_", "", normalize(r["title"])) or r["candidate_id"]

def triage(raw, rechecks, indexed):
    groups = defaultdict(list)
    for r in raw:
        groups[title_key(r)].append(r["candidate_id"])
    for r in raw:
        result = derive(r, rechecks, indexed)
        result["same_title_ids"] = "|".join(k for k in groups[title_key(r)] if k != r["candidate_id"])
        yield result

def sources(root):
    for file in ("synthesis/excluded_papers.csv","combined_results/deprioritized_screening_queue_reviewed.csv"):
        for r in read(root/"data"/file):
            if r["screening_decision"]=="exclude":
                yield dict(candidate_id=f"R{int(r['rank']):05d}", priority=r["screening_priority"],
                           year=r["year"], title=r["title"], doi=r["doi"],
                           historical_reason=r["exclude_reason"], abstract_available="yes" if r["abstract"].strip() else "no")

def check(package, file, archive):
    papers, rechecks, indexed = metadata(package)
    actual = read(file)
    raw = [{key:r[key] for key in ("candidate_id","priority","year","title","doi","historical_reason","abstract_available")} for r in actual]
    if archive and raw != list(sources(archive)):
        raise ValueError("Archived metadata and distributed extract differ")
    ordered = list(triage(raw, rechecks, indexed))
    if ordered != actual:
        raise ValueError("Recomputed title triage or cross-links differ")
    ids = {r["candidate_id"] for r in raw}
    if len(ordered)!=1160 or len(ids)!=1160 or not (SOURCE_CASES | set(rechecks)) <= ids:
        raise ValueError("Check extract completeness and candidate IDs")
    print("Distinct normalized titles",len({title_key(r) for r in ordered}))
    print("Year bands",Counter(r["year_band"] for r in ordered))
    print("Blank archived reasons",sum(not r["historical_reason"] for r in ordered))
    print("Previous rechecks",Counter(r["title_recheck"] for r in ordered if r["title_recheck"]))
    print("Queue by record",Counter(r["queue"] for r in ordered))
    print("All titles",Counter(r["title_band"] for r in ordered))
    print("Six source cases",Counter(r["title_band"] for r in ordered if r["candidate_id"] in SOURCE_CASES))
    print("Previously included at recheck",Counter(r["title_band"] for r in ordered if r["title_recheck"]=="included"))
    print("Reference titles",Counter(classify(r["title"])["title_band"] for r in papers))
    print("Reference titles outside both cue groups", [r["study_id"] for r in papers if classify(r["title"])["title_band"]=="other"])

if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package",type=Path, default=BASE, help="Extracted research data root")
    parser.add_argument("--archive",type=Path,help="Optional original screening archive root for source reconciliation")
    args=parser.parse_args()
    check(args.package,BASE/"methodology"/FILE,args.archive)
