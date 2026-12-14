"""Recompute the survey counts and check the VOSviewer network from coded papers.

Run python analysis/reproduce_counts.py to compare with the reference CSV.
Use --output reproduced.csv to generate a fresh CSV without reading that file.
Only Python's standard library is required (Python 3.9 or later).
"""
import argparse
import csv
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ("group", "category", "n", "denominator", "percentage", "note")
# This order defines node IDs 1–7, 8–12 and 13–17 in the exported network.
PURPOSES = ("instruction", "assessment", "sequencing", "teaching", "reflection",
            "simulation", "infrastructure")
MECHANISMS = ("document_retrieval", "knowledge_graph", "ontology_semantic_web",
              "learner_model", "competency_outcome")
OUTCOMES = ("technical_output", "perceptions_usability", "assisted_task_performance",
            "human_learning", "teacher_workflow")
FEATURES = ("dialogue", "retrieval", "structured_domain_knowledge", "learner_state",
            "planning", "external_tool_use", "multi_agent_coordination")


def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def records(name):
    raw = json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8-sig"))
    return raw["records"] if isinstance(raw, dict) else raw


def verify_network(dimensions):
    """Match node memberships and all nonzero links across different dimensions."""
    nodes = [(dimension, members) for dimension, groups in enumerate(dimensions)
             for members in groups.values()]
    folder = ROOT / "visualization"
    exported = read_csv(folder / "vosviewer_nodes.csv")
    memberships = {int(r["node_id"]): set(r["paper_ids"].split("|")) for r in exported}
    expected = {i: members for i, (_, members) in enumerate(nodes, 1)}
    if len(exported) != len(nodes) or memberships != expected:
        raise ValueError("VOSviewer node membership differs from the paper codes")
    links = {}
    for (i, (a, left)), (j, (b, right)) in combinations(enumerate(nodes, 1), 2):
        if a != b and left & right:
            links[i, j] = len(left & right)
    edges = read_csv(folder / "vosviewer_edges.csv")
    observed = {(int(r["source_node_id"]), int(r["target_node_id"])): int(r["shared_papers"])
                for r in edges}
    if len(edges) != len(links) or links != observed:
        raise ValueError("VOSviewer link weights differ from cross-dimension intersections")
    print(f"Verified {len(nodes)} nodes and {len(links)} links, "
          f"including {sum(n >= 5 for n in links.values())} shared by at least five papers.")


def compute():
    papers = read_csv(ROOT / "data" / "papers.csv")
    review = records("review_extraction")
    context = records("architecture_context")
    purposes = records("educational_purposes")
    workflow = records("teacher_workflow")
    assessed = [r for r in records("assessment_conditions") if r["result_reported"] == "yes"]
    ids = {f"S{i:03}" for i in range(1, 134)}
    for rows in (papers, review, context, purposes):
        if len(rows) != len(ids) or {r["study_id"] for r in rows} != ids:
            raise ValueError("Each core dataset must cover S001–S133 once each")

    purpose = {p: {r["study_id"] for r in purposes if p in r["purpose_groups"]} for p in PURPOSES}
    outcome = {o: {r["study_id"] for r in review if o in r["outcome_type"]} for o in OUTCOMES}
    grounding = {m: {r["study_id"] for r in review if r["grounding_levels"][m] in (4, 5)}
                 for m in MECHANISMS}
    operational = set.union(*grounding.values())
    verify_network((purpose, grounding, outcome))
    if {r["study_id"] for r in assessed} != outcome["human_learning"]:
        raise ValueError("Reported assessment conditions and assessments cover different papers")
    if Counter(r["study_id"] for r in workflow) != Counter(outcome["teacher_workflow"]):
        raise ValueError("Teacher workflow records must cover the workflow papers once each")

    result = []

    def add(group, category, n, denominator=len(ids), note=""):
        row = (group, category, str(n), str(denominator), f"{100 * n / denominator:.1f}", note)
        result.append(dict(zip(FIELDS, row)))

    def count(group, values, order=None):
        counts = Counter(values)
        for key in order or sorted(counts):
            add(group, key, counts[key], sum(counts.values()))

    for year, n in sorted(Counter(r["citation_year"] for r in papers).items()):
        note = "Cited version year; eligibility ends 2026-06-30." if year == "2026" else "Cited version year."
        add("publication_year", year, n, note=note)
    count("primary_design", (r["design"] for r in review))
    for label, members in outcome.items():
        add("outcome", label, len(members), note="Overlapping paper categories; "
            "human_learning means assessment findings, not demonstrated benefit.")
    count("assessment_findings_status", (r["assessment_findings"] for r in review))

    for mechanism in MECHANISMS:
        group = "grounding:" + mechanism
        levels = Counter(r["grounding_levels"][mechanism] for r in review)
        for level in range(6):
            add(group, f"level_{level}", levels[level])
        add(group, "level_unclear", levels[None])
        for key, threshold in (("documented", 1), ("represented_or_higher", 3),
                               ("operational_or_directly_evaluated", 4)):
            add(group, key, sum(levels[x] for x in range(threshold, 6)))

    statuses = sorted({r["implementation_status"] for r in context})
    count("context:implementation_status", (r["implementation_status"] for r in context))
    for field in ("educational_level", "facing"):
        count("context:" + field, (r[field]["value"] for r in context))
    for field in FEATURES:
        count("architecture:" + field, (r[field]["value"] for r in context),
              ("yes", "unclear", "not_documented", "no"))
        for status in statuses:
            add("architecture:" + field, status, sum(r[field]["value"] == "yes" and
                r["implementation_status"] == status for r in context))
    count("represented_learner_state_origin", (r["learner_state_origin"]["value"]
          for r in context if r["learner_state"]["value"] == "yes"))
    count("teacher_workflow_evidence_form", (r["evidence_form"] for r in workflow))

    for name, members in purpose.items():
        group = "purpose:" + name
        add(group, "all", len(members))
        add(group, "operational_grounding", len(members & operational))
        for label, measured in outcome.items():
            add(group, label, len(members & measured))
            add(group, label + ":operational_grounding", len(members & measured & operational))

    # A paper can have several results under one condition. Count it once per category.
    denominator = len(outcome["human_learning"])
    for field in ("ai_availability", "scoring_agent", "timing_category"):
        for category in sorted({r[field] for r in assessed}):
            n = len({r["study_id"] for r in assessed if r[field] == category})
            add("assessment:" + field, category, n, denominator,
                "Distinct papers with at least one identifiable finding; categories overlap.")
    n = len({r["study_id"] for r in assessed if r["transfer_result_reported"] == "yes"})
    add("assessment:transfer", "reported_separate_result", n, denominator)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write a new file instead of comparing counts")
    args = parser.parse_args()
    rows = compute()
    if args.output:
        with args.output.open("x", encoding="utf-8-sig", newline="") as stream:
            writer = csv.DictWriter(stream, fieldnames=FIELDS)
            writer.writeheader()
            writer.writerows(rows)
        print(f"Wrote {len(rows)} rows to {args.output}.")
    else:
        expected = read_csv(ROOT / "analysis" / "manuscript_counts.csv")
        if rows != expected:
            raise ValueError("Counts differ. Use --output with a new filename to compare the rows.")
        print(f"Verified {len(rows)} rows in manuscript_counts.csv.")


if __name__ == "__main__":
    main()
