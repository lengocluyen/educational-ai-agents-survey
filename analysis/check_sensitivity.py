"""Reproduce the matched tasks in Appendix B and the single-rule alternatives.

Run python analysis/check_sensitivity.py. Only survey_coding.csv and evidence.json
are read. Paper identifiers link source judgments to the analysis. Counts refer
to distinct papers, even when several measures test the same input.
"""
import argparse
import json
from pathlib import Path

if __package__:
    from .dataset import DATA, MECHANISMS, indexed, read_csv
else:
    from dataset import DATA, MECHANISMS, indexed, read_csv


def require(condition, label):
    if not condition:
        raise ValueError(f"Check {label}")


def task_sets(sid, check, key):
    """Return all categories, categories tested anywhere and those tested on the task."""
    roles = check[key + "_roles"]
    require(set(roles) <= set(MECHANISMS) and set(roles.values()) <=
            {"input", "both", "output", "unclear"}, sid + " task roles")
    active = {m for m, role in roles.items() if role != "unclear"}
    inputs = {m for m, role in roles.items() if role in {"input", "both"}}
    anywhere, same, seen = set(), set(), set()
    for measure in check.get("measures", []):
        # A missing relation means this measure was used by the other coding only.
        if key not in measure:
            continue
        category = measure["mechanism"]
        endpoint = measure["endpoint"]
        pair = category, endpoint
        require(pair not in seen and category in active and endpoint.strip() and
                measure["locator"].strip(), sid + " measure or source location")
        seen.add(pair)
        relation = measure[key]
        require(relation in {"same_action", "intermediate", "downstream", "other_task",
                             "unclear"}, sid + " relation to selected task")
        anywhere.add(category)
        if relation == "same_action":
            same.add(category)
    return active, inputs, anywhere, same


def task_table(evidence):
    checks = {s: e["task_check"] for s, e in evidence.items() if "task_check" in e}
    require(len(checks) == 40, "task-check scope")
    require(all(r["task"] and r["locator"] and r["basis"] and r["suggestion_accepted"]
                and r["options"] in (1, 2) for r in checks.values()), "task evidence")
    require(sum(r["options"] == 2 for r in checks.values()) == 15, "alternative suggestions")
    rows, eligible, complete = {}, {}, {}
    for key in ("coding", "checked"):
        sets = {s: task_sets(s, r, key) for s, r in checks.items()}
        # An output that is also an input counts. An output alone does not.
        keep = {s for s, (active, inputs, _, _) in sets.items()
                if len(active) >= 2 and inputs == active}
        eligible[key] = keep
        totals = [len(keep)]
        across, task = 2, 3
        for col in (across, task):
            totals.append(sum(bool(sets[s][col]) for s in keep))
            fully = {s for s in keep if sets[s][col] == sets[s][0]}
            totals.append(len(fully))
        complete[key] = {s for s in keep if sets[s][task] == sets[s][0]}
        rows[key] = tuple(totals)
    require(eligible["coding"] == eligible["checked"] ==
            checks.keys() - {"S089", "S168"}, "input-only matched set")
    require(complete["checked"] == complete["coding"] | {"S024"},
            "Inquizzitor learner-profile alignment")
    require(rows == {"coding": (38, 28, 2, 13, 1), "checked": (38, 28, 4, 13, 2)},
            "Appendix B task totals")
    return rows


def alternatives(papers, evidence):
    """Apply one stated change at a time to the same full-survey paper codes."""
    common = {s for s, p in papers.items() if p["common"] == "yes"}
    tested = {s for s in common if papers[s]["action_tests"] != "-"}
    varied = {s for s in common if papers[s]["action_comparisons"] != "-"}
    alternative = {s: e["alternative_action"] for s, e in evidence.items()
                   if e.get("alternative_action")}
    require(alternative.keys() <= common and len(alternative) == 4, "answer tasks")
    generated = {s for s, items in alternative.items()
                 if any(m["alternative_relation"] == "same_action" for m in items)}
    answers = (tested - alternative.keys()) | generated
    require(answers == tested | {"S135", "S145"}, "answer-generation evidence")
    require("S020" in common - tested and "C" in papers["S020"]["tested"]
            and evidence["S020"]["decision"]["locator"], "CODE-GEN alignment")
    require("R00622" in varied and papers["R00622"]["action_comparisons"] == "L"
            and evidence["R00622"]["decision"]["locator"], "simulated profile")
    learners = {s for s, p in papers.items() if p["learner"] == "yes"}
    policies = {s for s in learners if papers[s]["learner_comparison"] != "none"}
    components = {s for s in policies if papers[s]["learner_comparison"] in {"module", "narrow"}}
    require({"S096", "R00128"} <= policies - components and "R00054" in components,
            "ChipXR, SeisTutor and the fuzzy tutor")
    require(all(evidence[s].get("learner_contrast") for s in
                ("S096", "R00128", "R00054", "S160")), "learner contrasts")
    boundaries = {s: e["assessment_boundary"] for s, e in evidence.items()
                  if e.get("assessment_boundary")}
    process = {s for s, r in boundaries.items() if r["classification"] == "process"}
    assessed = {s for s, r in boundaries.items() if r["classification"] == "assessed"}
    require(process == {"S077", "S134"} and process.isdisjoint(learners)
            and assessed == {"S160"} and assessed <= learners - policies
            and all(b["same_component_and_outcome"] == "no" and b["source_location"]
                    for b in boundaries.values()), "assessment boundary evidence")
    rows = {
        "Decision tested": (len(tested), len(common)),
        "Select answer generation": (len(answers), len(common)),
        "Count reconstructed item alignment": (len(tested | {"S020"}), len(common)),
        "Component varied at the decision": (len(varied), len(common)),
        "Exclude simulated profile variation": (len(varied - {"R00622"}), len(common)),
        "Learner component comparisons": (len(components), len(learners)),
        "Count discussion and debugging": (len(components), len(learners | process)),
        "Exclude assisted diagnostic exercise": (len(components), len(learners - assessed)),
        "Require the same opportunity to initiate help": (len(policies - {"S096"}), len(learners)),
        "Treat SeisTutor as one module": (len(components | {"R00128"}), len(learners)),
        "Require a specified alternative estimator": (len(components - {"R00054"}), len(learners)),
    }
    require(list(rows.values()) == [(14, 46), (16, 46), (15, 46), (4, 46), (3, 46),
                                    (3, 57), (3, 59), (3, 56), (11, 57), (4, 57), (2, 57)],
            "Appendix B alternatives")
    return rows


def source_versions(papers, evidence):
    def coverage(alternative):
        result = {}
        for sid, row in papers.items():
            alt = evidence[sid].get("source", {}).get("alternative_copy", {}) if alternative else {}
            if alt.get("technical", row["technical"]) != "yes":
                continue
            active = set(row["active"].split("|")) - {"-"}
            if len(active) < 2:
                continue
            tested = set(row["tested"].split("|")) - {"-"}
            if alt.get("learner_model") == 4:
                tested.discard("L")
            result[sid] = "all" if active == tested else "some" if tested else "none"
        return result

    require({s for s, e in evidence.items() if "alternative_copy" in e.get("source", {})}
            == {"S050", "S117"}, "Source-copy comparison")
    primary = coverage(False)
    require(len(primary) == 74 and primary == coverage(True), "Source versions")
    checks = {s for s, e in evidence.items() if e.get("decision", {}).get("source_check") == "yes"}
    common = {s for s, r in papers.items() if r["common"] == "yes"}
    tested = {s for s in common if papers[s]["action_tests"] != "-"}
    varied = {s for s in tested if papers[s]["action_comparisons"] != "-"}
    require(len(checks & common) == 30 and tested <= checks and len(varied) == 4,
            "Decision check coverage")


def verify(folder=DATA):
    papers = indexed(read_csv(folder / "survey_coding.csv"), "paper")
    evidence = indexed(json.loads((folder / "evidence.json").read_text(encoding="utf-8-sig")),
                       "source evidence", expected=papers.keys())
    source_versions(papers, evidence)
    print("Matched tasks | Papers | Across tasks (any, all) | Selected task (any, all)")
    for name, row in task_table(evidence).items():
        print(name, *row)
    for name, (numerator, denominator) in alternatives(papers, evidence).items():
        print(name, f"{numerator}/{denominator}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    verify(parser.parse_args().data)
