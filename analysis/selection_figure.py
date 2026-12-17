"""Reproduce the consolidated selection ledger and Figure 1.

Run python analysis/selection_figure.py to check data/selection_flow.csv, or
append --write to regenerate the ledger. Only figure rendering needs ReportLab.
The stage assigned to each candidate reflects the eligibility decision. A later
check of a source for an already screened-out record is not a new candidate.
The count of selected reports does not establish a retrieval attempt for each.
"""
import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def require(ok, message):
    if not ok:
        raise ValueError(f"Check Figure 1. {message}")


def index(records, key):
    result = {r[key]: r for r in records}
    require(len(result) == len(records) and "" not in result, f"Duplicate or empty {key}.")
    return result


def selection_counts(data, write=False):
    """Match the two search routes, decision stages and final survey manifest."""
    source = data.parent / "methodology"
    registry = index(table(source / "selection_records.csv"), "report_id")
    original = {key: r for key, r in registry.items()
                if r["selection_route"] not in {"known_study", "openalex"}}
    detailed = {k for k, r in registry.items() if r["disposition"] == "included"}
    require(detailed == set(index(table(data / "papers.csv"), "study_id")),
            "The detailed paper list differs from the selection records.")

    # The counts of database exports and manual additions are archived totals.
    # We cannot attribute the five unlinked reports to particular manual entries.
    exports, manual = 1147 + 351, 5
    early = set(index(table(source / "early_exclusion_screen.csv"), "candidate_id"))
    metadata = set(index(table(source / "metadata94.csv"), "record"))
    primary = {v for r in original.values()
               if r["selection_route"] not in {"title_recheck", "metadata_recheck"}
               for v in r["database_candidate_ids"].split("|") if v}
    database = early | metadata | primary
    require(len(early) + len(metadata) + len(primary) == len(database)
            and database == {f"R{i:05}" for i in range(1, 1459)},
            "The screening sources do not partition the database records.")
    duplicates = exports - len(database)
    screened = len(database) + manual

    # These two files supply source evidence for the 14 entries whose earlier
    # status alone did not demonstrate that a report was available.
    boundary = index(table(source / "selection_boundaries.csv"), "record_id")
    evidence = index(table(source / "selection_evidence.csv"), "report_id")
    historical = {k for k, r in original.items()
                  if r["disposition"] in {"earlier_removal", "earlier_exclusion"}}
    require(not boundary.keys() & evidence.keys()
            and boundary.keys() | evidence.keys() == historical
            and all(r["pages"] and re.fullmatch("[0-9a-f]{64}", r["source_sha256"])
                    for r in [*evidence.values(), *boundary.values()]),
            "The two evidence files do not cover the historical exclusions.")
    for key, row in evidence.items():
        require(row["candidate_id"] == original[key]["database_candidate_ids"]
                and row["reason"] == original[key]["reason"] and row["evidence"],
                f"Missing or mismatched source evidence for {key}.")

    ledger = {}

    def add(key, links, decision, title, basis):
        require(key not in ledger and title, f"Duplicate or incomplete report {key}.")
        ledger[key] = dict(report=key, linked_records=links, decision=decision,
                           evidence=basis, title=title)

    for k, r in original.items():
        state = r["disposition"]
        if state == "excluded_metadata":
            require(k == "NR032" and r["retrieval"] == "language_metadata",
                    "Check language screening.")
            continue
        basis = "selection_records.csv"
        if k in historical:
            state = "excluded"
            if k in boundary:
                require("full-text" in boundary[k]["assessment_basis"], k)
                basis = "selection_boundaries.csv"
            else:
                basis = "selection_evidence.csv"
        elif state == "unavailable":
            require(r["retrieval"] in {"no_full_text", "partial_preview"}, k)
            state = "no_usable_full_text"
        else:
            require(state in {"included", "excluded"} and r["retrieval"] == "article_available", k)
        add(k, r["database_candidate_ids"], state, r["title"], basis)

    # Papers with only a title, abstract, or metadata and a negative decision
    # belong at screening. Cases left open for lack of adequate text stay in
    # the denominator selected for full-text review.
    stages = index(table(data / "selection_stages.csv"), "group")
    sources = {"early": "screening_reassessment.csv", "metadata": "metadata94.csv",
               "targeted": "priority24.csv"}
    status = {"include": "included", "exclude": "excluded", "duplicate": "linked_version",
              "unresolved": "unresolved"}
    shared = set()
    seen = set()
    for group, name in sources.items():
        records = index(table(source / name), "record")
        expected = stages[group]
        require(not seen & records.keys() and records.keys() <= (metadata if group == "metadata" else early),
                f"Check IDs in {name}.")
        seen.update(records)
        require(len(records) == int(expected["records"]), f"Check number of rows in {name}.")
        for field, categories in [("status", status), ("source_type", ["full_text", "metadata", "abstract"])]:
            observed = Counter(r[field] for r in records.values())
            require(all(observed[k] == int(expected[k]) for k in categories)
                    and set(observed) <= set(categories), f"Check {field} in {name}.")
        for k, r in records.items():
            if r["source_type"] == "full_text":
                state = status[r["status"]]
                if k == "R00037":
                    require(state == "excluded" and "matches S010" in r["reason"], k)
                    state = "linked_version"
            elif r["status"] == "unresolved":
                state = "no_usable_full_text"
            else:
                continue
            if k in ledger:
                require(state == ledger[k]["decision"] == "no_usable_full_text", k)
                ledger[k]["evidence"] += " + " + name
                shared.add(k)
            else:
                add(k, k, state, r["title"], name)
    require(shared == {"R00008", "R00565"}, "Check overlap in the availability records.")

    links = [i for r in ledger.values() for i in r["linked_records"].split("|") if i]
    require(len(links) == len(set(links)) and set(links) <= database,
            "Each linked record must occur only once.")
    unmatched = {k for k, r in ledger.items() if not r["linked_records"]}
    require(unmatched == {"U005", "S122", "XH005", "XH006", "XH007"},
            "Check reports without database identifiers.")
    merged = sum(r["linked_records"].count("|") for r in ledger.values())
    screened_out = len(database - set(links))
    require((screened_out, merged) == (1099, 4)
            and screened_out + merged + len(ledger) == screened, "Check record-to-report conversion.")
    counts = Counter(r["decision"] for r in ledger.values())
    selected = len(ledger)
    assessed = selected - counts["no_usable_full_text"]
    require(counts == {"included": 213, "no_usable_full_text": 92, "excluded": 50,
                       "linked_version": 2, "unresolved": 3},
            "Check the consolidated eligibility outcomes.")

    oa_rows = index(table(source / "openalex_screening.csv"), "openalex_key")
    run = json.loads((source / "openalex_run.json").read_text(encoding="utf-8-sig"))
    oa = Counter(r["decision"] for r in oa_rows.values())
    dates = {"from_publication_date:2019-01-01", "to_publication_date:2026-06-30"}
    require(len(run["queries"]) == 2 and oa == run["decisions_after_key_matching"]
            and all(dates <= set(q["request_parameters"]["filter"].split(",")) for q in run["queries"]),
            "Check the OpenAlex title searches.")
    overlap = {r["report_id"] for r in oa_rows.values()
               if r["decision"] in {"already_included", "title_recheck", "recovered"}}
    additional = {k for k in detailed if registry[k]["selection_route"] == "openalex"}
    known = {k for k in detailed if registry[k]["selection_route"] == "known_study"}
    eligible = len(oa_rows) - oa["screened_out"] - oa["linked_version"] - oa["unavailable"]
    included = {k for k, r in ledger.items() if r["decision"] == "included"}
    require(additional == {r["report_id"] for r in oa_rows.values() if r["decision"] == "new_inclusion"}
            and overlap <= included and len(known) == 1
            and eligible == len(overlap) + len(additional), "Check additional sources and overlaps.")
    all_papers = index(table(data / "expanded_papers.csv"), "record")
    require(included.isdisjoint(additional | known)
            and included | additional | known == all_papers.keys()
            and detailed == {k for k, r in all_papers.items() if r["cohort"] == "detailed"}
            and len(all_papers) == 233, "The survey manifest does not match the two routes.")

    output = data / "selection_flow.csv"
    if write:
        with output.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=next(iter(ledger.values())), lineterminator="\n")
            writer.writeheader()
            writer.writerows(ledger.values())
    require(table(output) == list(ledger.values()), "Regenerate data/selection_flow.csv using --write.")
    return dict(exports=exports, manual=manual, duplicates=duplicates, screened=screened,
                screened_out=screened_out, merged=merged, selected=selected, assessed=assessed,
                counts=counts, oa=len(oa_rows), oa_counts=oa, eligible=eligible, overlap=len(overlap),
                new_oa=len(additional), known=len(known), total=len(all_papers))


def paper_flow(data, Chart):
    """Draw the checked flow at manuscript width."""
    from reportlab.lib.colors import HexColor
    from reportlab.pdfbase.pdfmetrics import stringWidth

    n = selection_counts(data)
    oa, counts = n["oa_counts"], n["counts"]
    selected, assessed = n["selected"], n["assessed"]
    a, b, total = counts["included"], n["new_oa"] + n["known"], n["total"]
    chart=Chart(402, 'Selection of papers for the KAIS survey')
    c=chart.c
    c.setSubject('Selection of papers, adapted from PRISMA 2020, Page et al., doi:10.1136/bmj.n71')
    ink,muted,blue,green,brown='#17232E','#364550','#2D4D68','#245343','#7A4930'
    light,bank,frame='#EEF3F6','#F2F6F3','#7990A1'
    def rect(x,y,w,h,fill,edge=None,lw=.55):
        c.setFillColor(HexColor(fill))
        if edge:
            c.setStrokeColor(HexColor(edge))
            c.setLineWidth(lw)
        c.rect(x,chart.h-y-h,w,h,stroke=bool(edge),fill=1)
    def label(x,y,txt,size=8.5,strong=False,col=ink,w=360,align='center'):
        actual=stringWidth(txt,'VeraBold' if strong else 'Vera',size)
        if actual>w:raise ValueError((txt,actual,w))
        chart.label(x,y,txt,size,strong,col,align)
    def edge(x,y,u,v,col=blue,size=.8):
        chart.line(x,y,u,v,col,size)
    def arrow(x,y,u,v,col=blue,dash=False):
        c.saveState()
        if dash:c.setDash(2.4,1.7)
        dx,dy=(1,0) if x<u else (0,1)
        edge(x,y,u-3.5*dx,v-3.5*dy,col)
        c.restoreState()
        p=c.beginPath()
        p.moveTo(u,chart.h-v)
        for k in (-1,1):
            p.lineTo(u-4.1*dx+k*2.15*dy,chart.h-v+4.1*dy+k*2.15*dx)
        p.close()
        c.setFillColor(HexColor(col))
        c.drawPath(p,stroke=0,fill=1)
    def rail(y,h,title):
        col=green if title=='Included' else blue
        rect(.5,y,17,h,bank if col==green else light)
        c.saveState()
        c.translate(9,chart.h-y-h/2)
        c.rotate(90)
        c.setFillColor(HexColor(col))
        c.setFont('VeraBold',8.4)
        c.drawCentredString(0,-2.8,title)
        c.restoreState()
    def box(x,y,w,heading,number,notes=(),side=False):
        color=brown if side else blue
        rect(x,y,w,49,'#FCF9F6' if side else '#FFFFFF','#B09A8C' if side else frame)
        label(x+w/2,y+9.4,heading,8.05,True,color if side else ink,w-3)
        label(x+w/2,y+(24 if len(notes)<2 else 22.3),f'{number:,}',11.7,True,color,w-4)
        for j,t in enumerate(notes):
            label(x+w/2,y+(38.3 if len(notes)==1 else 33.6+j*9.3),t,7.65,False,muted,w-3)
    left,mid,right=24,136,250
    lw,mw,rw=101,99,120
    xl,xm,xr=left+lw/2,mid+mw/2,right+rw/2
    edge(.5,1,370,1,ink,.88)
    label(4,11.8,'Publication window',8.7,True,ink,133,'left')
    label(367,11.8,'1 January 2019 to 30 June 2026',8.7,False,ink,213,'right')
    edge(.5,22,370,22,ink,.52)
    rail(28,75,'Identification')
    rail(115,110,'Screening')
    rail(237,60,'Eligibility')
    rail(306,94,'Included')
    for x,w,t in [(left,211,'Original collection'),(right,rw,'Additional sources')]:
        label(x+w/2,36,t,9.45,True,ink,w)
        edge(x,46,x+w,46,blue,.83)
    for y in (54,115,176,237):
        yy=y+(29 if y==237 else 24.5)
        arrow(left+lw+.2,yy,mid-.5,yy,brown)
        if y!=237:
            for x in (xl,xr):arrow(x,y+49.4,x,y+60.6)
    box(left,54,lw,'Records identified',n['exports']+n['manual'],[f"{n['exports']:,} from databases",f"{n['manual']} added manually"])
    box(mid,54,mw,'Duplicates',n['duplicates'],['Removed before','screening'],True)
    box(right,54,rw,'OpenAlex records',n['oa'],['Two title searches'])
    box(left,115,lw,'Records screened',n['screened'],['Titles and abstracts','where available'])
    box(mid,115,mw,'Records removed',n['screened']-selected,['Screened out','or merged'],True)
    box(right,115,rw,'After screening',n['eligible']+oa['unavailable'],[f"{oa['screened_out']} outside scope",f"{oa['linked_version']} related versions"])
    def stage(x,y,w,labels,count,accent=False):
        rect(x,y,w,49,'#FCF9F6' if accent else '#FFFFFF','#B09A8C' if accent else frame)
        for j,t in enumerate(labels):
            label(x+w/2,y+11+j*10.4,t,8.35,True,brown if accent else ink,w-3)
        label(x+w/2,y+37,f'{count:,}',12.8,True,brown if accent else blue,w-4)
    stage(left,176,lw,['Selected for','full-text review'],selected)
    stage(mid,176,mw,['No usable','full text'],counts['no_usable_full_text'],True)
    box(right,176,rw,'Full texts assessed',n['eligible'],[f"{oa['unavailable']} unavailable"])
    rect(left,237,lw,57,'#FFFFFF',frame)
    label(xl,250,'Full texts assessed',8.35,True,ink,lw-2)
    label(xl,261,'for eligibility',8.4,True,ink,lw-2)
    label(xl,279,str(assessed),13,True,blue,lw-5)
    rect(mid,237,mw,57,'#FCF9F6','#B09A8C')
    label(xm,247,'Not included',8.5,True,brown,mw-4)
    for j,(k,t) in enumerate([('excluded','excluded'),('linked_version','linked versions'),('unresolved','unresolved')]):
        label(xm,260+j*11.3,f'{counts[k]} {t}',8.12,False,ink,mw-4)
    rect(right,237,rw,57,'#FFFFFF',frame)
    label(xr,249,'New eligible papers',8.4,True,ink,rw-4)
    label(xr,265,str(n['new_oa']),12.8,True,blue,rw-4)
    label(xr,282,f"{n['overlap']} already counted",7.9,False,muted,rw-5)
    for x in (xl,xr):arrow(x,294.5,x,306.6,green)
    for x,w,count,note in [(left,211,a,'From the original collection'),
                            (right,rw,b,f"{n['new_oa']} plus {n['known']} known paper")]:
        rect(x,307,w,46,bank,green,.72)
        label(x+w/2,316,'Papers included',8.6,True,green,w-6)
        label(x+w/2,330,str(count),13,True,green,w-5)
        label(x+w/2,345,note,7.9,False,ink,w-5)
    for x in (129.5,xr):edge(x,353.3,x,361,green)
    edge(129.5,361,xr,361,green)
    arrow(197,361,197,370.5,green)
    rect(left,371,346,28,blue)
    label(197,385,f'Papers included in the survey   (n = {total})',10.7,True,'#FFFFFF',335)
    return chart.finish()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Reproduce the consolidated selection ledger.")
    parser.add_argument("--data", type=Path, default=Path(__file__).resolve().parents[1] / "data")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Regenerate data/selection_flow.csv.")
    mode.add_argument("--check", action="store_true", help="Check the published ledger (default).")
    args = parser.parse_args()
    result = selection_counts(args.data, write=args.write)
    print("Original collection, selected / assessed / included:",
          result["selected"], result["assessed"], result["counts"]["included"])
    print("Additional papers:", result["new_oa"] + result["known"], "Total:", result["total"])
