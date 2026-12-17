# Reproduce the archived screening and assisted forms before tracing agent inputs.
"""Reproduce the action-level analysis and Tables B.1 and B.2 from Online Resource 2.

Run with Python 3.9 or later. These are consistency checks on released
classifications. Source interpretation is documented in the evidence files.
"""
from collections import Counter
from check_decision_evidence import index, rows, data, require


def main():
    papers = index(data("methodology/baseline/review_extraction.json"))
    selection = index([x for x in rows("methodology/selection_records.csv")
                       if x["disposition"] == "included"], "report_id")
    all_ids = set(papers)
    require(all_ids == selection.keys(), "Included records")
    tech = {k for k, p in papers.items() if "technical_output" in p["outcome_type"]}
    human = {k for k, p in papers.items() if "human_learning" in p["outcome_type"]}
    active = {(k, m) for k, p in papers.items() for m, level in p["grounding_levels"].items()
              if level in (4, 5)}
    tested = {(k, m) for k, m in active if papers[k]["grounding_levels"][m] == 5}
    audit = rows("methodology/baseline/mechanism_audit.csv")
    types = {(r["study_id"], r["mechanism"]): r["test_type"] for r in audit if r["level"] == "5"}
    require(tested == types.keys() and set(k for k, m in tested) <= tech, "All tests in technical group")
    require(Counter(types.values()) == {"output": 29, "comparison": 16,
                                        "fidelity": 4, "representation": 15}, "Principal tests")
    nactive = Counter(k for k, m in active)
    multi = {k for k in tech if nactive[k] >= 2}
    links = index(rows("data/decision_links.csv"))
    shared = {k for k in links if links[k]["linkage_status"] == "all_linked"}
    require(multi == links.keys() and len(shared) == 40, "Common actions")
    tests = rows("data/action_tests.csv")
    events = set()
    priority = ("comparison", "fidelity", "output", "representation")
    observed_types = {}
    for r in tests:
        k, m = r["study_id"], r["mechanism"]
        require(all(v.strip() for v in r.values()) and types[k, m] == r["principal_test_type"],
                k + " missing evidence or test type")
        if k in multi:
            require((r["action"], r["action_group"]) ==
                    (links[k]["focal_action"], links[k]["linkage_status"]), k + " action")
        else:
            require(nactive[k] == 1 and r["action_group"] == "single", k + " single action")
        require(r["measure_type"] in priority, k + " evidence type")
        observed_types.setdefault((k, m), set()).add(r["measure_type"])
        events.add((k, m, r["tested_task"], r["endpoint"]))
    require({pair: min(kinds, key=priority.index) for pair, kinds in observed_types.items()} == types,
            "Principal evidence type follows the hierarchy across all endpoints")
    require(len(events) == len(tests) == 69 and {(k, m) for k, m, _, _ in events} == tested,
            "All 64 pairs and their distinct outcomes")
    require(Counter(r["relation"] for r in tests) ==
            {"same_action": 32, "intermediate": 24, "other_task": 5, "downstream": 7, "unclear": 1},
            "Task classification")
    print("Recorded measures", len(tests), "distinct pairs", len(tested),
          "distinct papers", len({k for k, m in tested}))
    same = {(r["study_id"], r["mechanism"]) for r in tests if r["relation"] == "same_action"}

    def matches(ids, pairs):
        return {(k, m) for k, m in pairs if k in ids}

    def coverage(ids, pairs=tested):
        n = Counter(k for k, m in matches(ids, pairs))
        complete = {k for k in ids if n[k] == nactive[k]}
        return len(ids - n.keys()), len(n.keys() - complete), len(complete)

    require([len(matches(shared, p)) for p in (active, tested, same)] == [103, 35, 16],
            "Common action denominators")
    require(coverage(shared) == (10, 28, 2) and coverage(shared, same) == (25, 14, 1),
            "Common action results")
    require({k for k in shared if coverage({k}, same)[2]} == {"S032"}, "DentEval")
    print("Common action. None / some / all by paper", coverage(shared),
          "and for the selected action", coverage(shared, same))
    roles = index(rows("data/action_roles.csv"))
    require(roles.keys() == shared, "One role record per paper")
    inputs = set()
    for k, row in roles.items():
        before = set(row["input_categories"].split("|"))
        produced = set(filter(None, row["output_only_categories"].split("|")))
        require(row["actor_function"] and row["basis"] and row["source_locator"]
                and row["action"] == links[k]["focal_action"] and not before & produced
                and before | produced == {m for s, m in active if s == k}, k + " roles")
        if not produced:
            inputs.add(k)
    require(shared - inputs == {"S089","S168"} and
            [len(matches(inputs, pairs)) for pairs in (active, tested, same)] == [99, 33, 14],
            "Two produced estimates")
    require(coverage(inputs) == (10, 26, 2) and coverage(inputs, same) == (25, 12, 1),
            "Inputs only")

    # Vary the focal stage across all four passage-selection tasks for course answers.
    variants = rows("data/answer_generation.csv")
    def record(r):
        return r["study_id"], r["mechanism"], r["tested_task"], r["endpoint"]
    qa = {"S134", "S135", "S144", "S145"}
    source = {record(r): r for r in tests if r["study_id"] in qa}
    require(set(source) == {record(r) for r in variants} and len(variants) == len(source) == 6,
            "All recorded outcomes for selection and answering")
    answer_same = {(k, m) for k, m in same if k not in qa}
    for r in variants:
        k, m, _, _ = record(r)
        ref = source[record(r)]
        require(all(r.values()) and ref["action"] == r["original_action"]
                and ref["relation"] == r["original_relation"]
                and r["alternative_relation"] in {"same_action", "intermediate", "downstream"},
                k + " alternative")
        if r["alternative_relation"] == "same_action":
            answer_same.add((k, m))
    require(answer_same - same == {("S135","knowledge_graph"), ("S145","document_retrieval")}
            and same <= answer_same and coverage(shared, answer_same) == (23,16,1)
            and coverage(inputs, answer_same) == (23,14,1), "Answer generation")
    no_global_goal = same - {("S038","competency_outcome")}
    require(coverage(shared, no_global_goal) == (26,13,1), "Omit the overall goal rating")
    for label, group, evidence in [("Main", shared, same), ("Inputs only", inputs, same),
                                   ("Answer generation", shared, answer_same),
                                   ("Answers and inputs only", inputs, answer_same),
                                   ("Omit goal relevance", shared, no_global_goal)]:
        counts_by_paper = coverage(group, evidence)
        require({k for k in group if coverage({k}, evidence)[2]} == {"S032"}, label)
        print(label, "papers with a match", sum(counts_by_paper[1:]), "/", len(group),
              "none, some, all", counts_by_paper)
    contrasts = index(rows("methodology/baseline/component_contrasts.csv"))
    broad = {p for p, t in types.items() if t == "comparison"}
    narrow = {(k, m) for k, m in broad if contrasts[k]["level"] == "narrow_change"}
    other = {p for p, t in types.items() if t != "representation"}
    for label, check, expected in (("Main", tested, (18, 34, 2)), ("Without representation", other, (25, 28, 1)),
                                   ("Component", broad, (42, 12, 0)), ("One change", narrow, (52, 2, 0))):
        result = coverage(multi, check)
        require(result == expected, label)
        print(label, len(multi), result)

    comp = rows("data/comparison_scope.csv")
    require(len(comp) == len({(r["sample"], r["record_id"]) for r in comp}) == 34, "Comparison keys")
    for r in comp:
        require(all(r.values()) and {r["component_rule"], r["policy_rule"]} <= {"yes", "no"}
                and (r["component_rule"] == "no" or r["policy_rule"] == "yes"), "Nested rules")
    exams = index(rows("data/assessment_comparisons.csv"))
    cases = index(rows("methodology/external_cases.csv"), "case_id")
    for r in comp:
        k = r["record_id"]
        if r["sample"] == "main_learner":
            require(exams[k]["component_comparison"] == r["component_rule"] and
                    exams[k]["conditions_or_analysis"] == r["comparison"], k + " assessment comparison")
        elif r["sample"] == "additional_learner":
            require(cases[k]["single_module_comparison"] == r["policy_rule"] and
                    cases[k]["contrast"] == r["comparison"], k + " external comparison")

    def counts(group, ids, core, wide):
        subset = [r for r in comp if r["sample"] == group]
        require({r["record_id"] for r in subset} == ids, group)
        c, p = ({r["record_id"] for r in subset if r[rule] == "yes"}
                for rule in ("component_rule", "policy_rule"))
        require((c, p) == (core, wide), group + " two definitions")
        print(group, len(ids), sorted(c), sorted(p))
        return c, p

    comp_ids, policy_ids = counts("main_learner", human, {"S144"}, {"S144", "S061", "S169", "S096"})
    active_human = human & nactive.keys()
    narrow_human = {k for k in comp_ids if contrasts[k]["level"] == "narrow_change"}
    without_channel = {r["record_id"] for r in comp if r["sample"] == "main_learner"
                       and r["policy_without_new_channel"] == "yes"}
    require(all(r["policy_without_new_channel"] ==
                ("no" if r["record_id"] == "S096" else r["policy_rule"]) for r in comp),
            "Contextual questions sensitivity")
    require(len(active_human) == 19 and len(human & {k for k, m in tested}) == 5
            and not narrow_human and comp_ids <= without_channel <= policy_ids <= active_human
            and without_channel == {"S144", "S061", "S169"}, "Learner denominators")
    print("Learner assessments", len(human), "active", len(active_human), "component",
          len(comp_ids), "single operation", len(narrow_human), "policy", len(policy_ids),
          "excluding added channels", len(without_channel))
    adapt = {"Yannier", "Tithi", "Rimac", "Koike"}
    counts("additional_learner", set(cases), adapt, adapt)
    counts("simulation", {"S077"}, {"S077"}, {"S077"})
    counts("classroom_process", {"S077"}, set(), set())
    scope = index(rows("methodology/instructional_scope.csv"), "record_id")
    extra = {"XH007", "XH010", "XH011", "U005"}
    require(scope.keys() == all_ids | extra and all(scope[k]["decision"] == "outside_exclude"
            and scope[k]["historical_sample"] == "excluded" for k in extra), "Outside records")
    require(all(scope[k]["historical_sample"] == "included" and scope[k]["decision"] in {"retain","exclude"}
                for k in all_ids), "Instructional sample")
    excluded = {k for k in all_ids if scope[k]["decision"] == "exclude"}
    require(Counter(scope[k]["scope_basis"] for k in excluded) ==
            {"research_simulation": 7, "infrastructure": 3, "institutional_service": 1}, "Scope exclusions")
    cut = all_ids - excluded
    target = {k for k, r in selection.items() if r["selection_route"] in ("title_recheck", "openalex")}
    initial = {k for k, r in selection.items() if r["selection_route"] == "archived"}
    require(len(target & contrasts.keys()) == 7 and len(matches(target, active) &
            {(k, "document_retrieval") for k in target}) == 22, "Targeted papers")
    for name, ids, expected in (
        ("Full", all_ids, (168, 79, 68, 2, 54, 1, 4, 27)),
        ("Without targeted", all_ids - target, (144, 57, 61, 2, 42, 0, 3, 25)),
        ("Initial", initial, (133, 52, 53, 2, 36, 0, 2, 23)),
        ("Instructional", cut, (157, 78, 65, 2, 51, 1, 4, 27))):
        material = Counter(m for k, m in matches(ids, active))
        result = (len(ids), material["document_retrieval"], material["competency_outcome"],
                  coverage(ids & multi)[2], len(ids & multi), len(ids & comp_ids),
                  len(ids & policy_ids), len(ids & human))
        require(result == expected, name + str(result))
        print(name, result)
    require(coverage(cut & multi) == (17, 32, 2) and coverage(cut & shared, same) == (24, 12, 1),
            "Instructional scope")
    for ids, expected in ((cut - {"S011"}, (17, 31, 2)), (cut | {"S031", "S055"}, (18, 33, 2)),
                          (cut | {"S080"}, (17, 33, 2))):
        require(coverage(ids & multi) == expected, "Scope alternatives")
    print("Instructional group", len(cut), coverage(cut & multi), coverage(cut & shared, same))


if __name__ == "__main__":
    main()
