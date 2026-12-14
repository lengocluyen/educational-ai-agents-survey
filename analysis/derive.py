"""Reproduce the grounding comparisons from the two coded data files.

Usage: python analysis/derive.py data --output reproduced.json
DATA contains architecture_context.json and review_extraction.json.
No changes to the input records, no imputation, and no new text coding.
"""

import argparse
import json
from pathlib import Path


MECHANISMS = (
    "document_retrieval", "knowledge_graph", "ontology_semantic_web",
    "learner_model", "competency_outcome",
)
COORDINATION = ("yes", "no", "not_documented", "unclear")
PENDING = "prior_author_check_confirmed_grounding_update_pending"
FIELDS = ("documented_1_to_5", "level_4", "level_5", "unresolved", "level_0")


def load_records(path):
    rows = json.loads(path.read_text(encoding="utf-8-sig"))
    indexed = {row["study_id"]: row for row in rows}
    if len(indexed) != len(rows):
        raise ValueError(f"{path}: duplicate study_id")
    return indexed


def join(data):
    architecture = load_records(data / "architecture_context.json")
    review = load_records(data / "review_extraction.json")
    expected = {f"S{i:03d}" for i in range(1, 134)}
    for label, records in (("architecture", architecture), ("review", review)):
        if records.keys() != expected:
            raise ValueError(f"{label}: unexpected or missing IDs {sorted(records.keys() ^ expected)}")
    result = {}
    for sid in sorted(review):
        coordination = architecture[sid]["multi_agent_coordination"]["value"]
        row = review[sid]
        levels = row["grounding_levels"]
        if coordination not in COORDINATION or levels.keys() != set(MECHANISMS):
            raise ValueError(f"{sid}: check mechanism names or coordination category")
        if any(x is not None and (type(x) is not int or x not in range(6))
               for x in levels.values()):
            raise ValueError(f"{sid}: unexpected grounding level")
        if not isinstance(row["outcome_type"], list):
            raise ValueError(f"{sid}: missing outcome list")
        if row["human_verification_status"] not in ("author_check_confirmed", PENDING):
            raise ValueError(f"{sid}: unexpected checking status")
        if row["assessment_findings"] not in ("yes", "no", "unclear"):
            raise ValueError(f"{sid}: unexpected assessment status")
        result[sid] = (
            coordination, "technical_output" in row["outcome_type"],
            row["assessment_findings"], row["human_verification_status"] == PENDING,
            *(levels[k] for k in MECHANISMS),
        )
    return result


def summary(rows):
    # Each row has one highest documented level per mechanism. Null stays unresolved.
    levels = [row[4:] for row in rows.values()]
    multiple = {
        sid: v[4:].count(5) for sid, v in rows.items()
        if sum(x in (4, 5) for x in v[4:]) >= 2
    }
    # Each row has its own comparison. A paper with two direct tests is
    # counted under "this type" for both, never again under "other only".
    targeting = {}
    by_mechanism = {}
    for index, name in enumerate(MECHANISMS):
        col = [cells[index] for cells in levels]
        selected = {sid: row[4:] for sid, row in rows.items() if row[4 + index] in (4, 5)}
        categories = {
            "this_type": [sid for sid, v in selected.items() if v[index] == 5],
            "only_other_types": [sid for sid, v in selected.items() if v[index] == 4 and 5 in v],
            "no_type": [sid for sid, v in selected.items() if 5 not in v],
        }
        targeting[name] = {
            "used_or_tested": len(selected),
            "counts": {key: len(ids) for key, ids in categories.items()},
            "paper_ids": categories,
        }
        by_mechanism[name] = [
            sum(x in (1, 2, 3, 4, 5) for x in col),
            col.count(4), col.count(5), col.count(None), col.count(0),
        ]
    return {
        "target_of_direct_evaluation": targeting,
        "retrieval_and_graph": {
            group: [sid for sid, v in rows.items() if v[4] in (4, 5) and v[5] in (4, 5)
                    and (column is None or v[column] == 5)]
            for group, column in (("paper_ids", None), ("retrieval_test", 4), ("graph_test", 5))
        },
        "papers": len(rows),
        "technical_output": sum(v[1] for v in rows.values()),
        "any_4_or_5": sum(4 in v or 5 in v for v in levels),
        "any_5": sum(5 in v for v in levels),
        "any_unresolved": sum(None in v for v in levels),
        "level_5_paper_mechanism_pairs": sum(v.count(5) for v in levels),
        "level_5_and_assessment_ids": [
            sid for sid, v in rows.items() if v[2] == "yes" and 5 in v[4:]
        ],
        "two_or_more_types_at_4_or_5": {
            "papers": len(multiple),
            "number_of_types_at_5_to_paper_count": {
                n: sum(t == n for t in multiple.values()) for n in range(len(MECHANISMS) + 1)
            },
        },
        "retrieval_4_with_another_type_at_5_ids": [
            sid for sid, v in rows.items() if v[4] == 4 and 5 in v[5:]
        ],
        "mechanisms": by_mechanism,
    }


def split_by_output(rows):
    return {
        "all_papers": summary(rows),
        "with_technical_output": summary({k: v for k, v in rows.items() if v[1]}),
        "without_technical_output_code": summary({k: v for k, v in rows.items() if not v[1]}),
    }


def derive(data):
    rows = join(data)
    return {
        "unit": "Paper. Papers may concern related systems or samples.",
        "reading": [
            "The outcome code applies to the whole paper, not each mechanism.",
            "Each mechanism has one code per paper. Null denotes unresolved.",
            "Documented covers levels 1 through 5. Used or tested covers levels 4 and 5. Level 0 means not documented.",
            "Level 5 includes direct tests such as agreement with reference judgments.",
            "Mechanisms overlap. Count each paper once for any_4_or_5 and any_5.",
        ],
        "mechanism_columns": FIELDS,
        "overall": split_by_output(rows),
        "by_multi_agent_coordination": {
            c: split_by_output({k: v for k, v in rows.items() if v[0] == c})
            for c in COORDINATION
        },
        "sensitivity_excluding_pending_grounding_updates": split_by_output(
            {k: v for k, v in rows.items() if not v[3]}
        ),
        "paper_columns": [
            "multi_agent_coordination", "technical_output", "assessment_findings",
            "grounding_update_pending", *MECHANISMS,
        ],
        "papers_by_id": rows,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("-o", "--output", type=Path, help="Defaults to standard output")
    args = parser.parse_args()
    if args.output and args.output.resolve() in {
        (args.data / name).resolve() for name in ("architecture_context.json", "review_extraction.json")
    }:
        parser.error("Choose an output path different from the source files.")
    text = json.dumps(derive(args.data), indent=2, allow_nan=False)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
