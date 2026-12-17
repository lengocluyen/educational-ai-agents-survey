# Reproduce the archived screening and assisted forms before tracing agent inputs.
"""Reproduce the decision, comparison and coverage checks in Sections 4 and Appendices A-B."""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def data(name):
    return json.loads((ROOT / name).read_text(encoding="utf-8-sig"))


def index(records, key="study_id"):
    result = {r[key]: r for r in records}
    if len(result) != len(records) or "" in result:
        raise ValueError(f"Check duplicate or missing {key}")
    return result


def require(condition, message):
    if not condition:
        raise ValueError(message)


def check_fifth_form():
    """Check proposed, recorded and analyzed values without assuming independent ratings."""
    form = index(rows("methodology/decision_review.csv"), "worksheet_id")
    sections = Counter(r["category"] for r in form.values())
    require(len(form) == 82 and sections == {"links": 54, "component": 16, "external": 5,
                                             "outcome": 3, "boundary": 4}, "Fifth form coverage")
    inventory = {r["study_id"]: r["source_pdf_sha256"] for r in rows("data/papers.csv")}
    selection = index(rows("methodology/selection_records.csv"), "report_id")
    links = index(rows("data/decision_links.csv"))
    contrasts = index(rows("methodology/baseline/component_contrasts.csv"))
    outcomes = index(rows("data/outcome_boundaries.csv"))
    cases = index(rows("methodology/external_cases.csv"), "case_id")
    boundaries = index(rows("methodology/selection_boundaries.csv"), "record_id")
    expected = {"links": {k: v["linkage_status"] for k, v in links.items()},
                "component": {k: v["level"] for k, v in contrasts.items()},
                "outcome": {k: v["classification"] for k, v in outcomes.items()},
                "external": {k: v["meets_functional_criterion"] for k, v in cases.items()},
                "boundary": {"S056": "include", "XH007": "unclear", "XH010": "unclear", "XH011": "unclear"}}
    require(set(form) == {s + "-" + k for s, mapping in expected.items() for k in mapping},
            "Worksheet IDs or section coverage")
    sources = {}
    changed = set()
    for item, r in form.items():
        key, kind = r["record_key"], r["category"]
        require(item == kind + "-" + key and r["reviewer_answer"] == expected[kind][key], item + " answer")
        require(r["suggestion_viewed"] == "yes" and r["recorded_basis"] == "Original full text"
                and r["source_locator"].strip(), item + " evidence")
        require(r["reviewer_answer"] == r["proposed_answer"] and
                r["reviewer_module"] == r["proposed_module"], item + " primary decision")
        if kind == "links":
            require(r["final_inputs"] == links[key]["linked_mechanisms"], item + " input linkage")
            if r["reviewer_inputs"] != r["proposed_inputs"]:
                changed.add(item)
            require(r["reviewer_inputs"] == r["final_inputs"] or r["resolution"], item + " explanation")
        else:
            require(not (r["reviewer_inputs"] or r["final_inputs"] or r["proposed_inputs"]), item + " inputs")
        if kind == "external":
            require(r["reviewer_module"] == cases[key]["single_module_comparison"], item + " policy")
        if kind == "boundary" and key in boundaries:
            require(boundaries[key]["human_review"] == "unclear" and
                    selection[key]["disposition"] == "earlier_exclusion", item + " uncertain eligibility")
        if key in cases:
            source = cases[key]["source_sha256"]
        elif key in boundaries:
            source = boundaries[key]["source_sha256"]
        else:
            source = inventory[key]
        digest = r["source_sha256"]
        require(len(digest) == 64 and (digest == source or (key == "S168" and not source)), item + " source")
        require(sources.setdefault(key, digest) == digest, key + " copy mismatch")
    require(len(sources) == len(set(sources.values())) == 68 and len(set(sources) & inventory.keys()) == 60,
            "Distinct articles in fifth form")
    require(changed == {"links-S088"} and form["links-S088"]["reviewer_inputs"] ==
            "knowledge_graph|competency_outcome", "Reviewer's input selection for S088")
    require(form["links-S088"]["final_inputs"] == "knowledge_graph|learner_model|competency_outcome"
            and form["links-S088"]["resolution"], "Final S088 decision")
    require(selection["S056"]["disposition"] == "included", "Infrastructure inclusion")
    print("Fifth form", len(form), "items on", len(sources), "sources. Three unclear eligibility judgments.")


def main():
    check_fifth_form()
    papers = index(data("methodology/baseline/review_extraction.json"))
    selection = index([x for x in rows("methodology/selection_records.csv")
                       if x["disposition"] == "included"], "report_id")
    require(len(papers) == 168 and papers.keys() == selection.keys(), "Main sample")
    tech = {k for k, p in papers.items() if "technical_output" in p["outcome_type"]}
    learner = {k for k, p in papers.items() if "human_learning" in p["outcome_type"]}
    active = {k: {m for m, level in papers[k]["grounding_levels"].items() if level in (4, 5)}
              for k in tech}
    tested = {k: {m for m in active[k] if papers[k]["grounding_levels"][m] == 5} for k in tech}
    multi = {k for k in tech if len(active[k]) > 1}
    complete = {k for k in multi if tested[k] == active[k]}
    two = {k for k in multi if len(active[k]) == 2}

    def pairs(ids):
        return sum(len(tested[k]) for k in ids), sum(len(active[k]) for k in ids)

    def coverage(ids):
        return (sum(not tested[k] for k in ids),
                sum(0 < len(tested[k]) < len(active[k]) for k in ids), len(ids & complete))

    require(pairs(tech) == (64, 193) and pairs(tech - {"S056"}) == (63, 192), "Technical pairs")
    require(len(two) == 25 and len(multi - two) == 29 and complete <= two, "Category counts")
    require(coverage(multi) == (18, 34, 2), "Direct test coverage")
    print("Technical pairs tested/active", pairs(tech), "coverage (none, some, all)", coverage(multi))
    print("Coverage by active categories, two / three or more", coverage(two), coverage(multi - two))

    links = index(rows("data/decision_links.csv"))
    require(links.keys() == multi, "Shared action records")
    tests = rows("methodology/baseline/mechanism_audit.csv")
    for k, r in links.items():
        direct = {t["mechanism"] + " (" + t["test_type"] + ")" for t in tests
                  if t["study_id"] == k and t["test_type"] != "none"}
        require(set(r["direct_tests_in_paper"].split("|")) == (direct or {"none"}), k + " test list")
        require(r["evidence_in_paper"] == papers[k]["evidence_observed"] and
                r["outcome_locations"] == papers[k]["outcome_pages"] and
                r["educational_context"] == papers[k]["educational_context"], k + " outcomes")
        linked = set(filter(None, r["linked_mechanisms"].split("|")))
        require(set(r["active_mechanisms"].split("|")) == active[k], k + " active mechanisms")
        rules = {"all_linked": linked == active[k], "subset_linked": 2 <= len(linked) and linked < active[k],
                 "separate": not linked, "unclear": not linked}
        require(rules[r["linkage_status"]] and r["source_pages"] and r["rationale"], k + " evidence")
    shared = {k for k, r in links.items() if r["linkage_status"] == "all_linked"}
    counts = Counter(r["linkage_status"] for r in links.values())
    require(counts == {"all_linked": 40, "subset_linked": 10, "separate": 3, "unclear": 1}
            and coverage(shared) == (10, 28, 2), "Common action")
    print("Action linkage", dict(counts), "coverage among all linked", coverage(shared))

    old = index([r for r in rows("methodology/baseline/mechanism_audit.csv") if r["test_type"] == "comparison"])
    contrasts = index(rows("methodology/baseline/component_contrasts.csv"))
    require(old.keys() == contrasts.keys(), "Component records")
    for k, r in contrasts.items():
        require(r["mechanism"] == old[k]["mechanism"] and r["mechanism"] in tested[k]
                and all(r.values()), k + " comparison evidence")

    def extent(ids):
        return Counter(contrasts[k]["level"] for k in ids)

    require(extent(contrasts) == {"narrow_change": 3, "module_change": 10, "unclear": 3}
            and extent(multi & contrasts.keys()) == {"narrow_change": 2, "module_change": 8, "unclear": 2},
            "Comparison types")
    print("Comparison types, all papers", dict(extent(contrasts)), "multiple categories",
          dict(extent(multi & contrasts.keys())))
    exams = index(rows("data/assessment_comparisons.csv"))
    require(exams.keys() == learner and len(learner) == 27, "Learner assessments")
    matching = {k for k, r in exams.items() if r["component_comparison"] == "yes"}
    require(learner & contrasts.keys() == matching == {"S144"}, "Matched learner comparison")
    for k, r in exams.items():
        require(r["contrast_type"] == (contrasts[k]["level"] if k in matching else "none")
                and (k not in matching or r["mechanism"] == contrasts[k]["mechanism"]), k + " outcome link")
    require(extent(matching) == {"module_change": 1}, "Finance comparison")

    targeted = {k for k, r in selection.items() if r["selection_route"] in ("title_recheck", "openalex")}
    initial = {k for k, r in selection.items() if r["selection_route"] == "archived"}
    require(len(targeted) == 24 and len(contrasts.keys() & targeted) == 7, "Targeted additions")
    for group, expected in ((set(papers), (168, 54, 2, 27, 1)), (papers.keys() - targeted, (144, 42, 2, 25, 0)),
                            (initial, (133, 36, 2, 23, 0))):
        result = len(group), len(group & multi), len(group & complete), len(group & learner), len(group & matching)
        require(result == expected, "Inclusion route counts " + str(result))
        print("Papers, multiple, complete, assessed, matched", *result)

    edge = index(rows("data/outcome_boundaries.csv"))
    broad = {k for k, r in edge.items() if r["classification"] == "process"}
    assisted = {k for k, r in edge.items() if r["classification"] == "assessed"}
    require(broad == {"S077", "S134"} and assisted == {"S160"}, "Outcome boundary cases")
    require(broad <= contrasts.keys() and all(r["same_component_and_outcome"] == "no" for r in edge.values()),
            "Check the outcome and intervention in the same experiment")
    require(len(learner | broad) == 29 and len(learner - assisted) == 26 and not matching & edge.keys(),
            "Assessment sensitivity")
    print("Learner papers, broadened / primary / excluding assisted diagnosis", len(learner | broad),
          len(learner), len(learner - assisted), "matched", sorted(matching))

    screen = index(rows("methodology/coverage_screen.csv"), "position")
    queries = data("methodology/coverage_queries.json")["queries"]
    expected = {r["query"]: r["total_hits"] for r in queries}
    require(expected == {"A": 12, "B": 22, "C": 4} and
            set(screen) == {f"{q}{n:02}" for q, total in expected.items() for n in range(1, total+1)}
            and len({r["openalex_id"] for r in screen.values()}) == 38, "Exploratory search positions")
    check = Counter(r["indicator"] for r in screen.values())
    require(check == {"external_case": 3, "unresolved": 2, "prediction": 18, "other_endpoint": 8,
                      "different_comparator": 3, "other_format": 4}, "Focused comparisons")
    cases = index(rows("methodology/external_cases.csv"), "case_id")
    require({k for k, r in screen.items() if r["indicator"] == "external_case"} == {"A03", "A08", "B05"}
            and set(cases) == {"Koike", "Tithi", "Rimac", "Yannier", "LearnLM"}, "External studies")
    require({k for k, r in cases.items() if r["single_module_comparison"] == "yes"} ==
            {"Koike", "Tithi", "Rimac", "Yannier"}, "External policies")
    require(len({x["source_sha256"] for x in cases.values()}) == len(cases)
            and all(x["locations"] for x in cases.values()), "Source records")
    require(not {x["bibkey"] for x in cases.values()} & {x["bibkey"] for x in rows("data/papers.csv")},
            "Keep the external papers separate")
    boundaries = index(rows("methodology/selection_boundaries.csv"), "record_id")
    require(len(boundaries) == 9 and {k for k, r in boundaries.items() if r["scope_assessment"] == "boundary"}
            == {"XH007", "XH010", "XH011"}, "Selection boundaries")
    print("Additional title checks", dict(check), "external case studies", len(cases))


if __name__ == "__main__":
    main()
