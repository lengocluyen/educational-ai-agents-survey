# Reproduce the archived screening and assisted forms before tracing agent inputs.
"""Verify the consolidated flow and the detailed subset records offline."""
import csv
import json
from pathlib import Path
from selection_figure import selection_counts
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    flow = selection_counts(ROOT / "data")
    print("Figure 1: original collection / additional sources / total",
          flow["counts"]["included"], flow["new_oa"] + flow["known"], flow["total"])
    print("Detailed subset: selection records and verification exercises")
    papers = rows("data/papers.csv")
    ids = {p["study_id"] for p in papers}
    check(len(ids) == len(papers), "Duplicate paper ID")
    for field in ("doi", "source_pdf_sha256", "bibkey"):
        values = [r[field].strip().lower() for r in papers if r[field].strip()]
        check(len(set(values)) == len(values), "Duplicate " + field)
    decisions = rows("methodology/selection_records.csv")
    check(len(decisions) == len({r["report_id"] for r in decisions}) == 254,
          "Check the linked selection inventory")
    review = rows("methodology/author_review.csv")
    check(len(review) == len({r["worksheet_id"] for r in review}) == 185,
          "Missing or duplicate worksheet items")
    check(Counter(r["final_decision"] for r in review) ==
          {"Include":36, "Exclude":50, "Unavailable":49, "Link only":10, "Agree with proposal":40},
          "Review outcomes")
    check({r["worksheet_id"] for r in review if r["author_adjudication"] == "yes"}
          == {"S165", "NR037"}, "Two adjudicated exclusions")
    linked = {r["report_id"]:r for r in decisions}
    status = {"included":"Include", "excluded":"Exclude", "excluded_metadata":"Exclude",
              "unavailable":"Unavailable"}
    for r in review:
        if r["record_file"].endswith("selection_records.csv"):
            check(status[linked[r["record_key"]]["disposition"]] == r["final_decision"],
                  "Worksheet and ledger differ for " + r["record_key"])
    check(all(r["supplementary_screening"] != "pending_author_check" for r in decisions),
          "Open screening entry")
    check(Counter(r["disposition"] for r in decisions if r["selection_route"] != "archived") ==
          {"included":35, "excluded":10, "excluded_metadata":1, "unavailable":49},
          "Follow-up dispositions")
    follow_up = rows("methodology/two_paper_review.csv")
    item_groups = {
        "S168": ("design", "retrieval", "learner", "criteria", "outcome"),
        "S169": ("design", "grounding", "assessment", "comparison", "appraisal", "overlap"),
    }
    expected_items = {sid + "-" + item: sid for sid, items in item_groups.items() for item in items}
    check(len(follow_up) == len(expected_items) and
          {r["worksheet_id"]: r["study_id"] for r in follow_up} == expected_items,
          "Missing, duplicate or misassigned follow-up item")
    accepted = {r["worksheet_id"]: r["record_key"] for r in review if r["final_decision"] == "Include"}
    for r in follow_up:
        check(accepted.get(r["source_record"]) == r["study_id"] and
              r["recorded_basis"] == "Original full text" and
              r["suggestion_used"] == "yes" and
              r["reviewer_answer"] == r["suggestion"] == "Agree with proposal" and
              r["proposal"] and r["suggested_section"], "Check " + r["worksheet_id"])
    earlier = [r["record_key"] for r in review if r["category"] == "Assessment comparison"]
    later = [r["study_id"] for r in follow_up if r["category"] == "Outcome and comparison"]
    check(len(earlier) == 26 and later == ["S169"] and
          Counter(earlier + later) == Counter(r["study_id"] for r in rows("data/assessment_comparisons.csv")),
          "Each learner comparison needs one matching review decision")
    included = [r for r in decisions if r["disposition"] == "included"]
    check(len(included) == len(ids) and {r["report_id"] for r in included} == ids,
          "Selection and paper identifiers disagree")
    routes = Counter(r["selection_route"] for r in included)
    check(routes == {"archived": 133, "openalex": 19, "title_recheck": 5,
                     "retrieval_check": 9, "eligibility_check": 1, "known_study": 1}, "First-inclusion totals")
    run = json.loads((ROOT / "methodology/openalex_run.json").read_text(encoding="utf-8"))
    results = rows("methodology/openalex_screening.csv")
    expected = [q["query_id"] + "." + str(i + 1)
                for q in run["queries"] for i in range(q["rows_returned"])]
    observed = [s for row in results for s in row["query_positions"].split("|")]
    check(Counter(expected) == Counter(observed), "Missing or duplicate OpenAlex position")
    check(Counter(r["decision"] for r in results) == run["decisions_after_key_matching"],
          "Screening decisions and search log disagree")
    for name, items, key, decision in [
        ("openalex", results, "study_id", "new_inclusion"),
        ("title_recheck", rows("methodology/title_recheck.csv"), "report_id", "included")
    ]:
        check({r[key] for r in items if r["decision"] == decision} ==
              {r["report_id"] for r in included if r["selection_route"] == name},
              "Included records disagree for " + name)
    version = rows("methodology/versions.csv")
    check({r["study_id"] for r in version if r["match_status"] != "journal_pdf_confirmed"}
          == {p["study_id"] for p in papers if p["publication_status_as_recorded"] == "explicit_preprint"},
          "Cited versions and preprint flags disagree")
    tests = [r for r in rows("methodology/baseline/mechanism_audit.csv") if r["test_type"] == "comparison"]
    mechanisms = Counter(r["mechanism"] for r in tests)
    check(mechanisms == {"document_retrieval": 7, "knowledge_graph": 5, "learner_model": 4},
          "Component comparisons have changed")
    compared = {r["study_id"] for r in tests}
    check(len(compared) == len(tests), "Multiple reported comparisons counted for one paper")
    findings = json.loads((ROOT / "methodology/baseline/review_extraction.json").read_text(encoding="utf-8"))
    status_by_id = {r["study_id"]: r["human_verification_status"] for r in findings}
    check(status_by_id["S168"] == "assisted_follow_up_five_items" and
          status_by_id["S169"] == "assisted_follow_up_six_items", "Follow-up verification status")
    appraisals = json.loads((ROOT / "data/assessment_appraisals.json").read_text(encoding="utf-8"))
    check([r["appraisal_review_status"] for r in appraisals if r["study_id"] == "S169"] ==
          ["assisted_follow_up_accepted_six_domains_together"], "S169 appraisal review")
    check({r["study_id"] for r in papers if r["related_paper_family"] == "F07"} == {"S061", "S169"},
          "MetaTutor related papers")
    assessed = {r["study_id"] for r in findings if "human_learning" in r["outcome_type"]}
    check(assessed & compared == {"S144"}, "Check assessment and comparison overlap")
    outcome_checks = rows("data/assessment_comparisons.csv")
    check(len(outcome_checks) == len(assessed) and {r["study_id"] for r in outcome_checks} == assessed,
          "Outcome-level comparison checks do not cover the assessed papers")
    check({r["study_id"] for r in outcome_checks if r["component_comparison"]=="yes"} == {"S144"},
          "Check the student comparison across all assessment papers")
    copies = rows("methodology/source_versions.csv")
    check({x["study_id"]:x["analysis_pdf_sha256"] for x in copies} ==
          {x["study_id"]:x["source_pdf_sha256"] for x in papers}, "Analysed copy mismatch")
    check(sum(x["additional_repository_copy"]=="yes" for x in copies)==18, "Baseline source flags")
    check(sum(x["exclude_repository_sensitivity"]=="yes" for x in copies)==51, "Combined source flags")
    check(len(copies) == len(ids) == 168, "Check source inventory")
    check(all("2019" <= x["eligibility_date"] <= "2026-06-30" and
              x["eligibility_date"] != "2026" and x["eligibility_basis"]
              for x in copies), "Date basis missing or outside the eligibility period")
    check(len(assessed) == 27 and sum("human_learning" in r["outcome_type"] and
          "technical_output" not in r["outcome_type"] for r in findings) == 17,
          "Check learner comparisons outside the technical subset")
    print("Follow-up coding items", len(follow_up), "reviewed learner comparisons", len(earlier + later))
    print("Detailed subset routes", dict(routes))
    print("Detailed subset selection inventory", dict(Counter(r["disposition"] for r in decisions)))
    print("OpenAlex positions", len(observed), "keys", len(results))
    print("Version checks", dict(Counter(r["match_status"] for r in version)))
    print("Component comparisons", dict(mechanisms), "with assessment", sorted(assessed & compared))


if __name__ == "__main__":
    main()
