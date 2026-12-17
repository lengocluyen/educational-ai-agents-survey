"""Reproduce the survey's grounding comparisons and the contributing paper IDs."""

import argparse
import json
from pathlib import Path

from dataset import CODES, DATA, MECHANISMS, TESTS, Survey

FIELDS = ("documented_1_to_5", "level_4", "level_5", "unresolved", "level_0")


def partition(groups):
    return {"counts": {k: len(v) for k, v in groups.items()},
            "paper_ids": {k: sorted(v) for k, v in groups.items()}}


def summary(d, ids):
    """IDs in each row are unique. A paper can contribute to several mechanisms."""
    targeting = {}
    by_mechanism = {}
    for name in MECHANISMS:
        selected = ids & d.operational[name]
        tested = ids & d.direct[name]
        targeting[name] = {
            "used_or_tested": len(selected),
            **partition({"this_type": tested, "only_other_types": (selected & d.any_test) - tested,
                         "no_type": selected - d.any_test}),
        }
        col = [d.levels[s][name] for s in ids]
        by_mechanism[name] = [
            sum(x in (1, 2, 3, 4, 5) for x in col),
            col.count(4), col.count(5), col.count(None), col.count(0),
        ]
    use = {s: sum(n in (4, 5) for n in d.levels[s].values()) for s in ids}
    direct = {s: list(d.levels[s].values()).count(5) for s in ids}
    multiple = {s for s in ids if use[s] >= 2}
    both = ids & d.operational["document_retrieval"] & d.operational["knowledge_graph"]
    retrieval = both & d.direct["document_retrieval"]
    graph = both & d.direct["knowledge_graph"]
    return {
        "papers": len(ids),
        "technical_output": len(ids & d.technical),
        "any_4_or_5": len(ids & d.any_use),
        "any_5": len(ids & d.any_test),
        "any_unresolved": sum(None in d.levels[s].values() for s in ids),
        "operational_paper_mechanism_pairs": sum(use.values()),
        "level_5_paper_mechanism_pairs": sum(direct.values()),
        "level_5_and_assessment_ids": sorted(ids & d.any_test & d.outcome["human_learning"]),
        "outcomes": {k: len(v & ids) for k, v in d.outcome.items()},
        "mechanisms": by_mechanism,
        "target_of_direct_evaluation": targeting,
        "two_or_more_types_at_4_or_5": {
            "papers": len(multiple),
            "number_of_types_at_5_to_paper_count": {
                n: sum(direct[s] == n for s in multiple) for n in range(len(MECHANISMS) + 1)
            },
            **partition({"all": {s for s in multiple if direct[s] == use[s]},
                         "partial": {s for s in multiple if 0 < direct[s] < use[s]},
                         "none": multiple - d.any_test}),
        },
        "retrieval_and_graph": {
            "paper_ids": sorted(both), "retrieval_test": sorted(retrieval),
            "graph_test": sorted(graph), "both_tested": sorted(retrieval & graph),
            "neither_tested": sorted(both - retrieval - graph),
        },
        "retrieval_4_with_another_type_at_5_ids": sorted(
            ids & d.operational["document_retrieval"] & (d.any_test - d.direct["document_retrieval"])
        ),
    }


def technical_tests(d, ids):
    """Only technical papers have complete operational pair coverage in the audit."""
    ids = ids & d.technical
    by_mechanism = {}
    papers = {k: set() for k in TESTS}
    pairs = {k: 0 for k in TESTS}
    for m in MECHANISMS:
        cells = {k: set() for k in TESTS}
        for s in ids & d.operational[m]:
            kind = d.tests[s, m]
            cells[kind].add(s)
            papers[kind].add(s)
            pairs[kind] += 1
        by_mechanism[m] = partition(cells)
    multiple = {s for s in ids if sum(n in (4, 5) for n in d.levels[s].values()) >= 2}
    return {
        "by_mechanism_and_test_type": by_mechanism,
        "pairs_by_test_type": pairs,
        "papers_by_test_type": partition(papers),
        "component_comparison_ids": sorted(papers["comparison"]),
        "component_comparison_among_multiple_ids": sorted(multiple & papers["comparison"]),
    }


def split_by_output(d, ids):
    return {
        "all_papers": summary(d, ids),
        "with_technical_output": {**summary(d, ids & d.technical), **technical_tests(d, ids)},
        "without_technical_output_code": summary(d, ids - d.technical),
    }


def derive(d):
    samples = d.samples()
    return {
        "unit": "Paper. Papers may concern related systems or samples.",
        "reading": [
            "The technical outcome code applies to the whole paper.",
            "One level per paper and mechanism. Null is unresolved and 0 means undocumented.",
            "Operational coverage includes levels 4 and 5. Direct testing requires level 5.",
            "Among papers with several operational mechanisms, all, partial and none refer "
            "to the number of these mechanisms that were directly tested.",
            "Test types are assigned to paper-mechanism pairs in technical papers. "
            "A paper with several mechanisms can contribute to several test types.",
            "A component comparison is a specific type of test. Direct evaluation alone "
            "does not establish the causal contribution of the mechanism.",
        ],
        "mechanism_columns": FIELDS,
        "overall": split_by_output(d, d.ids),
        "by_multi_agent_coordination": {
            c: split_by_output(d, {s for s, row in d.context.items()
                                   if row["multi_agent_coordination"]["value"] == c})
            for c in CODES
        },
        "by_purpose": {name: split_by_output(d, ids) for name, ids in d.purpose.items()},
        "sensitivity": {
            key: {"excluded_ids": sorted(d.ids - ids), **split_by_output(d, ids)}
            for key, ids in samples.items() if key != "overall"
        },
        "family_ids": {k: sorted(v) for k, v in sorted(d.families.items())},
        "papers_by_id": {
            s: {"technical_output": s in d.technical,
                "assessment_findings": d.review[s]["assessment_findings"],
                "multi_agent_coordination": d.context[s]["multi_agent_coordination"]["value"],
                "baseline_extraction_status": d.status[s], "six_fields_checked": s in d.assisted, "criterion_type": d.audit[s]["criterion_type"],
                "purpose_groups": d.purposes[s]["purpose_groups"],
                "levels": d.levels[s]} for s in sorted(d.ids)
        },
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, nargs="?", default=DATA)
    parser.add_argument("-o", "--output", type=Path, help="Defaults to standard output")
    args = parser.parse_args()
    if args.output and any(p.resolve() == args.output.resolve() for p in args.data.iterdir()):
        parser.error("Choose an output path different from the source files.")
    text = json.dumps(derive(Survey(args.data, full=True)), indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
