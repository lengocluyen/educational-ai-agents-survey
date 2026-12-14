"""Verify the documented selection, version and comparison records offline."""
import csv
import json
from pathlib import Path
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]


def rows(name):
    with (ROOT / name).open(encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def check(ok, label):
    if not ok:
        raise ValueError(label)


def main():
    papers = rows("data/papers.csv")
    ids = {p["study_id"] for p in papers}
    check(len(ids) == len(papers), "Duplicate paper ID")
    for field in ("doi", "source_pdf_sha256", "bibkey"):
        values = [r[field].strip().lower() for r in papers if r[field].strip()]
        check(len(set(values)) == len(values), "Duplicate " + field)
    decisions = rows("methodology/selection_records.csv")
    included = [r for r in decisions if r["disposition"] == "included"]
    check(len(included) == len(ids) and {r["report_id"] for r in included} == ids,
          "Selection and paper identifiers disagree")
    routes = Counter(r["selection_route"] for r in included)
    check(routes == {"archived": 133, "openalex": 19, "title_recheck": 5,
                     "retrieval_check": 8, "eligibility_check": 1}, "First-inclusion totals")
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
    tests = [r for r in rows("data/mechanism_audit.csv") if r["test_type"] == "comparison"]
    mechanisms = Counter(r["mechanism"] for r in tests)
    check(mechanisms == {"document_retrieval": 7, "knowledge_graph": 5, "learner_model": 4},
          "Component comparisons have changed")
    compared = {r["study_id"] for r in tests}
    check(len(compared) == len(tests), "Multiple controlled comparisons counted for one paper")
    findings = json.loads((ROOT / "data/review_extraction.json").read_text(encoding="utf-8"))
    assessed = {r["study_id"] for r in findings if "human_learning" in r["outcome_type"]}
    check(assessed & compared == {"S144"}, "Check assessment and comparison overlap")
    print("First-inclusion routes", dict(routes))
    print("Selection inventory", dict(Counter(r["disposition"] for r in decisions)))
    print("OpenAlex positions", len(observed), "keys", len(results))
    print("Version checks", dict(Counter(r["match_status"] for r in version)))
    print("Component comparisons", dict(mechanisms), "with assessment", sorted(assessed & compared))


if __name__ == "__main__":
    main()
