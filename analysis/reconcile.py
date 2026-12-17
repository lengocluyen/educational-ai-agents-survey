"""Verify Figure 1 against the screening evidence and the single paper-level survey.

By default the script only reads public files. Use --write to refresh the
446-row report index after changing the screening evidence.
"""
import argparse
import csv
import hashlib
import json
import re
from collections import Counter, defaultdict
from pathlib import Path


DATA = Path(__file__).resolve().parents[1] / "data"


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


def selection_counts(data=DATA, write=False):
    """Audit the original collection, the title searches and the known paper."""
    data = Path(data)
    source = data.parent / "methodology"
    records = index(table(source / "screening.csv"), "record")
    survey = index(table(data / "survey_coding.csv"), "study_id")
    # These are totals of export entries and reported manual additions.
    # No record-level match is assumed between the five additions and the
    # five candidates lacking a database identifier.
    exports, manual = 1147 + 351, 5
    database = {k for k in records if re.fullmatch(r"R\d{5}", k)}
    require(database == {f"R{i:05}" for i in range(1, 1459)}, "Check the database identifiers.")
    unlinked = set(records) - database
    require(unlinked == {"U005", "S122", "XH005", "XH006", "XH007"},
            "Check candidates with no database identifier.")
    screened = len(records)
    duplicates = exports - len(database)
    require(screened == exports + manual - duplicates, "Check the screened total.")
    # The seven sampling strata overlap neither each other nor the 65
    # entries whose abstract placed the relevant cues in one sentence.
    strata = defaultdict(list)
    for k, r in records.items():
        if r["abstract_group"]:
            strata[r["abstract_group"]].append(k)
    require(set(strata.pop("same_sentence")) ==
            {k for k, r in records.items() if r["route"] == "same_sentence"}
            and len(strata) == 7, "Check the abstract groups.")
    sample = set()
    for group in strata.values():
        ordered = sorted(group, key=lambda k: hashlib.sha256(
            ("KAIS-AGE-2026-12-16|" + k).encode()).hexdigest())
        sample.update(ordered[:10])
    require(len(sample) == 70 and sample ==
            {k for k, r in records.items() if r["route"] == "stratified_sample"},
            "The stratified screening sample differs from the stated rule.")
    prioritized = {k for k, r in records.items() if r["review_priority"]}
    checked = {k for k, r in records.items() if r["route"] == "adaptive_support"}
    require(prioritized == {k for group in strata.values() for k in group} - sample and
            checked <= prioritized and len(checked) == 24 and len(prioritized - checked) == 875,
            "Check screening priorities and the adaptive support check.")

    focus = index(table(source / "focused_screening.csv"), "record")
    require(len(focus) == 47 and focus.keys() == {i for i,r in records.items() if r["route"] == "focused_title"}
            and focus.keys() <= prioritized - checked and len(prioritized - checked - focus.keys()) == 828,
            "Focused review of priority B records")
    abstracts = {i for i, r in records.items() if r["route"] == "focused_abstract"}
    require(abstracts == {i for i, r in records.items() if r["review_priority"] == "B"
                        and r["abstract_available"] == "yes" and
                        r["screening_reason"] == "Specific screening reason unavailable."
                        and i in prioritized - checked - focus.keys()} and len(abstracts) == 16,
            "Priority B abstract review")
    require(len(prioritized - checked - focus.keys() - abstracts) == 812
            and Counter(records[i]["decision"] for i in abstracts) ==
            {"screened_out": 10, "no_usable_full_text": 5, "excluded": 1}
            and all(records[i]["source_location"] and records[i]["source_reference"] and
                    records[i]["reason"] != records[i]["screening_reason"] for i in abstracts),
            "Screening evidence for the 16 records")
    missing = {i for i in prioritized if records[i]["route"] == "reason_check"}
    remaining = prioritized - checked - focus.keys() - abstracts - missing
    require(len(missing) == 110 and len(remaining) == 702 and
            Counter(records[i]["abstract_available"] for i in missing) == {"yes": 73, "no": 37}
            and all(records[i]["screening_reason"] == "Specific screening reason unavailable."
                    and records[i]["source_location"] and records[i]["source_reference"] for i in missing)
            and all(records[i]["reason"] != "Specific screening reason unavailable."
                    for i in remaining | missing), "Classification of records without a reason")
    require(Counter(records[i]["decision"] for i in missing) == {'screened_out': 81, 'excluded': 4, 'included': 13, 'no_usable_full_text': 12},
            "Outcomes of the 110 screening checks")
    # Reconstruct the post hoc title screen with original evidence for its 22 matches.
    reviewed_titles = {i for i in remaining if records[i]["route"] == "title_cues"}
    titles = {i for i in remaining if records[i]["evidence_basis"] == "title"} | reviewed_titles
    patterns = ('\\b(agents?|tutor\\w*|adaptive|personali[sz]\\w*|virtual peer|simulat\\w*|automated|AI[- ](?:coach|teacher)|AI[- ]driven)\\b', '\\b(educat\\w*|teach\\w*|student\\w*|learners?|learning pathways?|classroom\\w*|curricul\\w*|train\\w*|university|assess\\w*|instruct\\w*|ESL|tutor\\w*|problem generation)\\b')
    require(len(titles) == 301 and len(reviewed_titles) == 22 and
            reviewed_titles == {i for i in titles if all(re.search(pattern, records[i]["title"], re.I)
                                                       for pattern in patterns)}, "Title screen")
    require(Counter(records[i]["decision"] for i in reviewed_titles) == {'included': 7, 'no_usable_full_text': 11, 'screened_out': 4}
            and all(records[i]["screening_reason"] and records[i]["source_location"]
                    and records[i]["source_reference"] for i in reviewed_titles), "Title decisions")
    evidence = index(json.loads((data / "evidence.json").read_text(encoding="utf-8-sig")), "study_id")
    for i in reviewed_titles:
        if records[i]["decision"] == "included":
            require(records[i]["uncertainty"] == survey[i]["verification_status"] ==
                    evidence[i]["verification_status"], f"Verification status for {i}")
    included = {i for i in missing if records[i]["decision"] == "included"}
    for record in included:
        sid = records[record]["report"]
        require(sid in survey and sid in evidence and
                records[record]["uncertainty"] == survey[sid]["verification_status"] ==
                evidence[sid]["verification_status"] == "An author verified the eligibility and coding of this paper.",
                f"Author verification for {record}.")
    require(Counter(records[i]["abstract_group"] for i in sample if records[i]["decision"] == "included")
            == {"across_sentences": 3, "context_only": 3, "missing_education_plus_cue": 2},
            "Included papers from the stratified sample")
    for sid, prior in (("R00053","XH010"),("R00175","XH011")):
        require(records[sid]["reference_id"] == prior and records[sid]["report"] == sid
                and records[sid]["decision"] == "included" and records[sid]["source_sha256"]
                == survey[sid]["source_sha256"], f"Check the version match for {sid}.")
    for sid, case in focus.items():
        r = records[sid]
        require(r["decision"] == case["decision"] and r["review_priority"] == "B"
                and r["screening_reason"] == case["initial_reason"]
                and r["source_reference"] == case["source"] and r["source_location"]
                and r["reason"] == case["rationale"], f"Check focused decision for {sid}.")
        if r["decision"] == "included":
            require(case["evidence_basis"] == "full_text" and case["author_decision"] == "included"
                    and case["code_review"] in {"accept", "pending"} and case["author_evidence"] == "full_text"
                    and survey[sid]["verification_status"] == case["verification"]
                    and survey[sid]["focused_check"] == "yes"
                    and (survey[sid]["separate_code_check"] == "yes") == (case["initial_code_review"] == "defer"),
                    f"Check the verification status for {sid}.")

    require({k for k,r in focus.items() if r["decision"]=="included"} ==
            {k for k,r in survey.items() if r["focused_check"]=="yes"}, "focused sample")
    require(sum(bool(r["author_decision"]) for r in focus.values())==11
            and sum(r["decision"]=="included" for r in focus.values())==10
            and all(r["code_review"]=="accept" for k,r in focus.items() if r["decision"]=="included" and k!="R00566")
            and sum(r["initial_code_review"]=="accept" for r in focus.values())==6
            and {k for k,r in focus.items() if r["initial_code_review"]=="defer" and r["clarification"]} == {"R00376","R00418","R00987"}
            and {k for k,r in focus.items() if r["author_decision"]=="excluded" and r["author_evidence"]=="full_text"} == {"R01216"},
            "author verification coverage")
    links, selected = defaultdict(list), {}
    screen = Counter(r["decision"] for r in records.values())
    for key, r in records.items():
        report, disposition = r["report"], r["decision"]
        require(r["title"].strip() and r["reason"].strip(), f"{key} lacks a title or a disposition note.")
        if disposition == "screened_out":
            require(not report, f"{key} both screened out and selected.")
            continue
        require(report and (key in database or report == key), f"Invalid link at {key}.")
        if key in database:
            links[report].append(key)
        if disposition == "merged":
            require(key in database and r["evidence_basis"] == "record_link", key)
            continue
        require(report not in selected, f"Duplicate report {report}.")
        if disposition == "no_usable_full_text":
            require(r["evidence_basis"] in {"abstract", "metadata", "partial_preview", "no_full_text"},
                    f"{report} has conflicting access information.")
        else:
            require(disposition in {"included", "excluded", "linked_version", "unresolved"}
                    and r["evidence_basis"] == "full_text", f"Check eligibility for {report}.")
        if report.startswith("XH"):
            require(r["source_location"] and r["eligibility_evidence"]
                    and re.fullmatch(r"[a-f0-9]{64}", r["source_sha256"]),
                    f"Missing exclusion evidence for {report}.")
        selected[report] = r

    require(links.keys() == selected.keys() - unlinked, "Orphaned or missing database links.")
    require({k for k, v in links.items() if len(v) > 1} == {"S018", "S073", "S090", "S113", "R00059"},
            "Check merged reports.")
    merged = sum(len(v) - 1 for v in links.values())
    screened_out = screen["screened_out"]
    require(screened_out + merged + len(selected) == screened and merged == screen["merged"],
            "Screening does not reconcile with the report count.")
    counts = Counter(r["decision"] for r in selected.values())
    assessed = len(selected) - counts["no_usable_full_text"]
    require(counts == {'included': 245, 'no_usable_full_text': 137, 'excluded': 57, 'linked_version': 2, 'unresolved': 5},
            "Unexpected eligibility totals.")
    require({k for k, r in selected.items() if r["decision"] == "unresolved"}
            == {'R00494', 'R00388', 'R00367', 'R01054', 'R00735'}, "Check the unresolved papers.")
    included = {k for k, r in selected.items() if r["decision"] == "included"}
    for report, matched in {"R00037": "S010", "R00360": "S035"}.items():
        r = selected[report]
        require(r["decision"] == "linked_version" and matched in r["reason"]
                and matched in included, f"Check the version link for {report}.")

    oa_rows = index(table(source / "openalex_screening.csv"), "openalex_key")
    run = json.loads((source / "openalex_run.json").read_text(encoding="utf-8-sig"))
    oa = Counter(r["decision"] for r in oa_rows.values())
    dates = {"from_publication_date:2019-01-01", "to_publication_date:2026-06-30"}
    positions = [pos for r in oa_rows.values() for pos in r["query_positions"].split("|")]
    expected = {f"{q['query_id']}.{i}" for q in run["queries"] for i in range(1, q["rows_returned"] + 1)}
    require(len(run["queries"]) == 2 and oa == run["decisions_after_key_matching"]
            and all(dates <= set(q["request_parameters"]["filter"].split(",")) for q in run["queries"])
            and len(positions) == len(expected) == run["source_rows"] and set(positions) == expected
            and len(oa_rows) == run["distinct_keys"], "Check the OpenAlex title searches.")
    overlap = {r["report_id"] for r in oa_rows.values()
               if r["decision"] in {"already_included", "title_recheck", "recovered"}}
    additional = {r["report_id"] for r in oa_rows.values() if r["decision"] == "new_inclusion"}
    eligible = len(oa_rows) - oa["screened_out"] - oa["linked_version"] - oa["unavailable"]
    require(overlap <= included and eligible == len(overlap) + len(additional),
            "Check publication matches across search routes.")
    known = {k for k, r in survey.items() if r["doi"].lower() == "10.1016/j.caeai.2025.100526"}
    require(known == {"S167"} and not included & additional and not known & (included | additional)
            and included | additional | known == survey.keys() and len(survey) == 265,
            "The included identifiers do not match survey_coding.csv.")

    # Both omissions start from this same population. Source routes are used
    # here only to check membership, never to create a second analytical table.
    for field, routes, extra, size in [
        ("omit_targeted", {"title_match"}, additional, 24),
        ("omit_two_groups", {"bibliographic_screen", "adaptive_support"}, set(), 29)
    ]:
        omit = extra | {i for i in included if selected[i]["route"] in routes}
        require(len(omit) == size and all(r[field] == ("yes" if i in omit else "no")
                                        for i, r in survey.items()), f"Check {field}.")

    ledger = [dict(report=k, linked_records="|".join(links.get(k, [])), decision=r["decision"],
                   evidence=r["evidence_basis"], title=r["title"]) for k, r in sorted(selected.items())]
    output = data / "selection_flow.csv"
    if write:
        with output.open("w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(file, fieldnames=ledger[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(ledger)
    require(table(output) == ledger, "Check data/selection_flow.csv or regenerate with --write.")
    return dict(exports=exports, manual=manual, duplicates=duplicates, screened=screened,
                screened_out=screened_out, merged=merged, selected=len(selected), assessed=assessed,
                counts=counts, oa=len(oa_rows), oa_counts=oa, eligible=eligible, overlap=len(overlap),
                new_oa=len(additional), known=len(known), total=len(survey))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="Regenerate data/selection_flow.csv.")
    mode.add_argument("--check", action="store_true", help="Check all selection records (default).")
    args = parser.parse_args()
    flow = selection_counts(args.data, write=args.write)
    print("Figure 1. Selected {}, assessed {}, included {} + {} = {} papers.".format(
        flow["selected"], flow["assessed"], flow["counts"]["included"],
        flow["new_oa"] + flow["known"], flow["total"]))


if __name__ == "__main__":
    main()
