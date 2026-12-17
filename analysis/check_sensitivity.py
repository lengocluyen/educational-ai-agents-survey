"""Reproduce the matched task check and the Appendix B sensitivity analyses.

Run python analysis/check_sensitivity.py. Use survey_coding.csv, evidence.json and
methodology/external_cases.csv. Paper identifiers link source judgments to the analysis. Each paper contributes once to paper totals.
The paired analysis counts distinct combinations of paper and input.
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
            "Task totals in verification exercise 6")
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
    require(boundaries["R00987"]["classification"] == "descriptive_recall"
            and "R00987" in learners - policies and "S134" not in learners,
            "Recall and debugging outcomes")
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
        "Exclude descriptive character recall": (len(components), len(learners - {"R00987"})),
        "Require the same opportunity to initiate help": (len(policies - {"S096"}), len(learners)),
        "Treat SeisTutor as one module": (len(components | {"R00128"}), len(learners)),
        "Require a specified alternative estimator": (len(components - {"R00054"}), len(learners)),
    }
    require(list(rows.values()) == [(15, 53), (17, 53), (16, 53), (5, 53), (4, 53), (3, 63), (3, 65), (3, 62), (3, 62), (11, 63), (4, 63), (2, 63)],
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
    require(len(primary) == 86 and primary == coverage(True), "Source versions")
    checks = {s for s, e in evidence.items() if e.get("decision", {}).get("source_check") == "yes"}
    common = {s for s, r in papers.items() if r["common"] == "yes"}
    tested = {s for s in common if papers[s]["action_tests"] != "-"}
    varied = {s for s in tested if papers[s]["action_comparisons"] != "-"}
    require(len(checks & common) == 29 and len(tested & checks) == 13 and len(varied & checks) == 4,
            "Decision check coverage")


def focused(papers, evidence, folder):
    """Compare the same papers under one different criterion at a time."""
    base = {i for i, r in papers.items() if r["focused_check"]=="no"}
    subset = {i for i, r in papers.items() if r["separate_code_check"]=="no"}
    require(len(base)==255 and len(subset)==262, "focused and follow-up samples")
    common = {i for i, x in papers.items() if x["common"] == "yes"}
    require({"S024","R00441","S045","R00486"} <= common, "profile and design examples")
    def profile(ids, broad):
        pairs = {(i, k) for i in ids for k in papers[i]["active"].split("|")}
        tests = {(i, k) for i in ids for k in papers[i]["action_tests"].split("|") if k != "-"}
        if broad:
            tests.add(("S024", "L"))
        touched = {i for i, k in tests}
        all_inputs = ids - {i for i, k in pairs - tests}
        return (len(touched), len(all_inputs), len(ids), sum(k=="L" for i,k in tests),
                sum(k=="L" for i,k in pairs), len(tests), len(pairs))
    require(profile(base & common,False)==(13, 2, 49, 2, 30, 15, 123) and
            profile(base & common,True)==(13, 3, 49, 3, 30, 16, 123), "profile sensitivity without focused title screen")
    require(profile(common,False)==(15, 2, 53, 3, 32, 18, 134)
            and profile(common,True)==(15, 3, 53, 4, 32, 19, 134), "learner input coverage")
    require(profile(subset & common,False)==(15, 2, 52, 3, 31, 18, 131) and
            profile(subset & common,True)==(15, 3, 52, 4, 31, 19, 131), "separately confirmed codes")
    cohort = read_csv(folder.parent / "methodology" / "screening.csv")
    samples = {r["sample"]:r for r in read_csv(folder/"survey_counts.csv")}
    for label, route in (("without_reason_check","reason_check"), ("without_stratified_inclusions","stratified_sample"), ("without_title_cues","title_cues"), ("without_hpo",None)):
        omit = {r["report"] for r in cohort if r["decision"]=="included" and r["route"]==route} if route else {"S080"}
        subset_ids = set(papers) - omit
        traced = subset_ids & common
        result = len(subset_ids), len(traced), profile(traced,False)[0], sum(papers[i]["action_comparisons"]!="-" for i in traced), sum(papers[i]["delayed"]=="yes" for i in subset_ids)
        require(result == tuple(int(samples[label][field]) for field in ("papers","decision","on_decision","varied","delayed")), label)
        print(label,"papers, decisions, tested, varied, delayed",result)
    inferred = samples["with_inferred_hpo_transfer"]
    fields = ("papers", "decision", "anywhere", "on_decision", "complete_decision", "varied")
    require(tuple(int(inferred[k]) for k in fields) == (265, 54, 33, 16, 2, 5),
            "Inferred transfer of learner information in HPO")
    print("Assume learner information reaches the HPO evaluator",
          f"{inferred['on_decision']}/{inferred['decision']} tested, {inferred['varied']} varied")
    changes = read_csv(folder/"independent_variation.csv")
    for label, records in (("All",changes),("Multiple",[r for r in changes if "|" in papers[r["study_id"]]["active"]])):
        count = [sum(r["separate_variation"]==k for r in records) for k in ("yes","no","unclear")]
        print(label,"papers, pairs, separate / joint / unclear",len({r["study_id"] for r in records}),len(records),count)
    alternatives = read_csv(folder.parent / "methodology" / "eligibility_sensitivity.csv")
    require(not set(papers) & {r["study_id"] for r in alternatives}, "sensitivity-only records")
    core = common - {"R00566"}
    require(profile(core,False)==(14, 2, 52, 2, 31, 16, 130)
            and sum(papers[i]["action_comparisons"]!="-" for i in core)==4,
            "Omission of the adaptive mathematics assessment")
    print("Omit R00566", len(core), "decisions,", profile(core,False)[0], "tested, 4 varied")
    expected = {"R01216": (266, 53, 15, 5)}
    require(len(alternatives)==1 and {r["study_id"] for r in alternatives}==set(expected), "alternative eligibility cases")
    for candidate in alternatives:
        sample = list(papers.values()) + [candidate]
        linked = [x for x in sample if x["common"]=="yes"]
        actual = (len(sample), len(linked), sum(x["action_tests"]!="-" for x in linked),
                  sum(x["action_comparisons"]!="-" for x in linked))
        require(actual == expected[candidate["study_id"]], "alternative decision coverage")
        print("If included",candidate["study_id"],"papers",len(sample),"decisions",len(linked),
              "tested",sum(x["action_tests"]!="-" for x in linked),
              "varied",sum(x["action_comparisons"]!="-" for x in linked))
    cases = read_csv(folder.parent / "methodology" / "external_cases.csv")
    require(len({x["case_id"] for x in cases}) == len(cases) == 5 and all(
        x["within_publication_window"] == x["meets_functional_criterion"] == "yes"
        and x["outcome"] and x["source_sha256"] for x in cases), "instructional studies")
    require(len({r["source_sha256"] for r in cases}) == 5 and
            not {x["source_sha256"] for x in cases} & {x["source_sha256"] for x in papers.values()},
            "duplicate tutoring source")
    extra = {x["case_id"] for x in cases if x["single_module_comparison"]=="yes"}
    require(extra == {"Rimac","Tithi","Yannier","Koike"}, "external component and policy comparisons")
    for group, ids in [("Survey",set(papers)),("Omit separately confirmed papers",subset),("Omit focused screen",base)]:
        shared = ids & common
        print(group, "any, all, decisions, learner tests/inputs, tested/total pairs")
        for broad in [False, True]:
            print("Include global fit" if broad else "Primary", profile(shared, broad))
        restricted = shared - {"S045","R00486","S027","R01025"}
        if group == "Survey":
            require((len(restricted),sum(papers[i]["action_tests"]!="-" for i in restricted),
                     sum(papers[i]["action_comparisons"]!="-" for i in restricted)) == (49, 14, 5),
                    "illustrative exclusions")
        print("Omit four illustrative design cases", len(restricted),
              "tested", sum(papers[i]["action_tests"]!="-" for i in restricted),
              "varied", sum(papers[i]["action_comparisons"]!="-" for i in restricted))
        learners = {i for i in ids if papers[i]["learner"] == "yes"}
        component = sum(papers[i]["learner_comparison"] in {"module","narrow"} for i in learners)
        policy = sum(papers[i]["learner_comparison"]!="none" for i in learners)
        print("Component, policy and learner papers", component, policy, len(learners))
        print("If the five distinct cases are counted", component + len(extra),
              policy + len(extra), len(learners) + len(cases))


def verify(folder=DATA):
    papers = indexed(read_csv(folder / "survey_coding.csv"), "paper")
    evidence = indexed(json.loads((folder / "evidence.json").read_text(encoding="utf-8-sig")),
                       "source evidence", expected=papers.keys())
    from survey_tables import checked_tables
    coverage = checked_tables(folder)["survey_coverage"]
    for row in coverage:
        print(row["rule"], row["papers"], row["none"], row["some"], row["all"])
    source_versions(papers, evidence)
    focused(papers, evidence, folder)
    print("Matched tasks | Papers | Across tasks (any, all) | Selected task (any, all)")
    for name, row in task_table(evidence).items():
        print(name, *row)
    for name, (numerator, denominator) in alternatives(papers, evidence).items():
        print(name, f"{numerator}/{denominator}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA)
    verify(parser.parse_args().data)
