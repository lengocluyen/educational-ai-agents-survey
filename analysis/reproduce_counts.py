"""Reproduce the survey counts and check the fixed-layout network.

From the repository root run python analysis/reproduce_counts.py.
See analysis/README.md for how to generate both outputs in a separate folder.
"""
import argparse
from collections import Counter
from pathlib import Path

from dataset import (CODES, CRITERIA, DATA, FEATURES, HERE, MECHANISMS, NEW,
                     PENDING, TESTS, Survey, read_csv, write_csv)
from derive import summary, technical_tests
from network import check_or_build

FIELDS = ("group", "category", "n", "denominator", "percentage", "note")


def compute(d):
    result = []
    ids = d.ids

    def add(group, category, n, denominator=len(ids), note=""):
        pct = f"{100 * n / denominator:.1f}" if denominator else ""
        row = (group, category, str(n), str(denominator), pct, note)
        result.append(dict(zip(FIELDS, row)))

    def count(group, values, order=None):
        counts = Counter(values)
        for key in order or sorted(counts):
            add(group, key, counts[key], sum(counts.values()))

    def distinct(group, rows, field, denominator):
        for value in sorted({r[field] for r in rows}):
            n = len({r["study_id"] for r in rows if r[field] == value})
            add(group, value, n, denominator, "Papers counted once per category. Categories overlap.")

    papers = d.papers.values()
    context = d.context.values()
    review = d.review.values()
    count("publication_year", (r["citation_year"] for r in papers))
    count("publication_status_as_recorded", (r["publication_status_as_recorded"] for r in papers))
    count("primary_design", (r["design"] for r in review))
    count("extraction_status", d.status.values())
    original = d.samples()["original_papers"]
    add("coverage", "original", len(original))
    add("coverage", "additional", sum(status == NEW for status in d.status.values()))
    add("coverage", "original_grounding_update_pending",
        sum(status == PENDING for status in d.status.values()), len(original))
    add("coverage", "related_papers", sum(len(m) for m in d.families.values()))
    add("coverage", "distinct_related_families", len(d.families), "",
        "Count of named families in papers.csv.")
    add("coverage", "primary_human_design", sum(r["design"].endswith("_human") for r in review))
    for label, measured in d.outcome.items():
        add("outcome", label, len(measured), note="Overlapping paper categories. "
            "human_learning indicates a reported assessment, regardless of benefit.")
    count("assessment_findings_status", (r["assessment_findings"] for r in review))
    count("appraisal_status", (r["assessment_findings"] for r in d.appraisals.values()))
    add("coverage", "appraised", len(d.appraisals))
    add("coverage", "technical_outcome_without_operational_type", len(d.technical - d.any_use),
        len(d.technical))
    add("coverage", "direct_test_and_assessment", len(d.any_test & d.outcome["human_learning"]))
    count("criterion_type", (r["criterion_type"] for r in d.audit.values()), CRITERIA)
    for k in CRITERIA[:3]:
        chosen = {s for s, r in d.audit.items() if r["criterion_type"] == k}
        documented = sum(v["competency_outcome"] in range(1, 6) for v in d.levels.values())
        add("criterion_type_among_documented", k, len(chosen), documented)
        add("criterion_type:" + k, "operational", len(d.operational["competency_outcome"] & chosen),
            len(chosen))
        add("criterion_type:" + k, "direct", len(d.direct["competency_outcome"] & chosen),
            len(chosen))

    for mechanism in MECHANISMS:
        group = "grounding:" + mechanism
        levels = Counter(row[mechanism] for row in d.levels.values())
        for level in range(6):
            add(group, f"level_{level}", levels[level])
        add(group, "level_unclear", levels[None])
        for key, threshold in (("documented", 1), ("represented_or_higher", 3),
                               ("operational_or_directly_evaluated", 4)):
            add(group, key, sum(levels[x] for x in range(threshold, 6)))
        add(group, "documented_or_unclear", len(ids) - levels[0])
    statuses = sorted({r["implementation_status"] for r in context})
    count("context:implementation_status", (r["implementation_status"] for r in context))
    for field in ("educational_level", "facing", "assessment_setting"):
        count("context:" + field, (r[field]["value"] for r in context))
    for field in FEATURES:
        count("architecture:" + field, (r[field]["value"] for r in context), CODES)
        for status in statuses:
            add("architecture:" + field, status, sum(r[field]["value"] == "yes" and
                r["implementation_status"] == status for r in context), note="Feature present and status applies.")
    count("represented_learner_state_origin", (r["learner_state_origin"]["value"]
          for r in context if r["learner_state"]["value"] == "yes"))
    workflow = d.work.values()
    count("teacher_workflow_evidence_form", (r["evidence_form"] for r in workflow))
    count("teacher_workflow_measurement_status", (d.review[s]["teacher_workflow_measured"] for s in d.work))
    for strand in sorted({k for r in workflow for k in r["strands"]}):
        rows = [r for r in workflow if strand in r["strands"]]
        add("teacher_workflow_strand", strand, len(rows), len(d.work), "Overlapping strands.")
        count("teacher_workflow_strand:" + strand, (r["evidence_form"] for r in rows))

    assessed = d.reported
    denominator = len(d.outcome["human_learning"])
    count("assessment_record_status", (r["result_reported"] for r in d.conditions))
    for field in ("ai_availability", "scoring_agent", "timing_category",
                  "transfer_administration", "transfer_result_reported"):
        distinct("assessment:" + field, assessed, field, denominator)
        count("reported_assessment_records:" + field, (r[field] for r in assessed))
    n = len({r["study_id"] for r in assessed if r["transfer_result_reported"] == "yes"})
    add("assessment:transfer", "reported_separate_result", n, denominator)
    for name, members in d.purpose.items():
        group = "purpose:" + name
        add(group, "all", len(members))
        add(group, "operational_grounding", len(members & d.any_use), len(members))
        add(group, "any_test", len(members & d.any_test), len(members))
        for label, measured in d.outcome.items():
            overlap = members & measured
            add(group, label, len(overlap), len(members))
            add(group, label + ":operational_grounding", len(overlap & d.any_use), len(overlap))
        for m, used in d.operational.items():
            add(group, m, len(members & used), len(members))
            subset = members & used & d.technical
            add(group, m + ":technical", len(subset), len(members & d.technical))
            add(group, m + ":technical_test", len(subset & d.direct[m]), len(subset))

    def test_summary(name, pool):
        technical = pool & d.technical
        sub = summary(d, technical)
        tests = technical_tests(d, pool)
        add(name, "papers", len(pool))
        add(name, "technical", len(technical), len(pool))
        add(name, "operational", sub["any_4_or_5"], len(technical))
        add(name, "direct", sub["any_5"], sub["any_4_or_5"])
        add(name, "component_comparison", len(tests["component_comparison_ids"]), sub["any_4_or_5"])
        many = sub["two_or_more_types_at_4_or_5"]
        add(name, "multiple", many["papers"], len(technical))
        for label, n in many["counts"].items():
            add(name, "multiple:" + label, n, many["papers"])
        add(name, "multiple:component_comparison", len(tests["component_comparison_among_multiple_ids"]),
            many["papers"])
        for k, members in sub["retrieval_and_graph"].items():
            denominator = len(technical) if k == "paper_ids" else len(sub["retrieval_and_graph"]["paper_ids"])
            add(name, "retrieval_and_graph:" + k, len(members), denominator)
        for mechanism, row in sub["target_of_direct_evaluation"].items():
            add(name, mechanism + ":operational", row["used_or_tested"], len(technical))
            for key, n in row["counts"].items():
                add(name, mechanism + ":" + key, n, row["used_or_tested"])
        for label in TESTS:
            add(name, "pairs:" + label, tests["pairs_by_test_type"][label],
                sub["operational_paper_mechanism_pairs"], "Technical paper-mechanism pairs.")
            add(name, "papers:" + label, tests["papers_by_test_type"]["counts"][label],
                sub["any_4_or_5"], "Papers with at least one such pair. Test types overlap.")
        add(name, "pairs:all_direct", sub["level_5_paper_mechanism_pairs"],
            sub["operational_paper_mechanism_pairs"], "Technical paper-mechanism pairs.")
        return tests

    tests = test_summary("technical", ids)
    for m, row in tests["by_mechanism_and_test_type"].items():
        for label, n in row["counts"].items():
            add("technical_tests:" + m, label, n, sum(row["counts"].values()))
    for name, group in d.samples().items():
        if name != "overall":
            test_summary("sensitivity:" + name, group)
    for name, group in d.purpose.items():
        test_summary("technical_by_purpose:" + name, group)
    for name in CODES:
        group = {sid for sid, row in d.context.items() if row["multi_agent_coordination"]["value"] == name}
        test_summary("technical_by_coordination:" + name, group)
    overall = summary(d, ids)
    add("overall", "operational", overall["any_4_or_5"])
    add("overall", "direct", overall["any_5"])
    for key, members in overall["retrieval_and_graph"].items():
        denominator = len(ids) if key == "paper_ids" else len(overall["retrieval_and_graph"]["paper_ids"])
        add("overall", "retrieval_and_graph:" + key, len(members), denominator)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA, help="Folder of public data files")
    parser.add_argument("--output", type=Path, help="Write counts instead of comparing reference CSV")
    net = parser.add_mutually_exclusive_group()
    net.add_argument("--network-output", type=Path, help="Write nodes and links into this folder")
    net.add_argument("--network", type=Path, help="Verify an existing folder of network files")
    args = parser.parse_args()
    if args.output and any(p.resolve() == args.output.resolve() for p in args.data.iterdir()):
        parser.error("Choose an output path different from the source files.")
    data = Survey(args.data)
    rows = compute(data)
    folder = args.network_output or args.network or args.data.parent / "visualization"
    check_or_build(data, folder, write=bool(args.network_output))
    if args.output:
        write_csv(args.output, rows)
        print(f"Wrote {len(rows)} rows to {args.output}.")
    else:
        expected = read_csv(HERE / "manuscript_counts.csv")
        if rows != expected:
            raise ValueError("Counts differ. Use --output with a new filename to compare rows.")
        print(f"Verified {len(rows)} rows in manuscript_counts.csv.")


if __name__ == "__main__":
    main()
