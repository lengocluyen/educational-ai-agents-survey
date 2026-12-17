"""Reproduce the assisted source check and the matched comparisons in Appendix B.

Run from Online Resource 2 with Python 3.9 or later. No private forms are needed.
A confirmed source check and use of a suggested answer describe the recorded
workflow. These fields cannot establish independent agreement.
"""
from collections import Counter
from check_decision_evidence import rows, data, index, require


def summary(ids, active, tested, same):
    """Deduplicate by paper and category before counting papers."""
    def counts(evidence):
        any_test = sum(bool(evidence[k]) for k in ids)
        all_test = sum(active[k] == evidence[k] for k in ids)
        return any_test, all_test
    return (len(ids), *counts(tested), *counts(same))


def main():
    review = index(data("methodology/assisted_action_review.json"))
    roles = index(rows("data/action_roles.csv"))
    links = index(rows("data/decision_links.csv"))
    papers = index(rows("data/papers.csv"))
    sources = index(rows("methodology/source_versions.csv"))
    group = {k for k, row in links.items() if row["linkage_status"] == "all_linked"}
    require(group == review.keys() == roles.keys() and len(group) == 40, "Review scope")
    survey = [m for m in rows("data/action_tests.csv") if m["study_id"] in group]
    active0 = {k: set(links[k]["active_mechanisms"].split("|")) for k in group}
    input0 = {k for k in group if not roles[k]["output_only_categories"]}
    tested0 = {k: set() for k in group}
    same0 = {k: set() for k in group}
    compared0 = set()
    for m in survey:
        k, c = m["study_id"], m["mechanism"]
        tested0[k].add(c)
        if m["relation"] == "same_action":
            same0[k].add(c)
            if m["measure_type"] == "comparison":
                compared0.add(k)

    active, tested, same = {}, {}, {}
    compared, shared, inputs = set(), set(), set()
    stats = Counter()
    categories = {"document_retrieval", "knowledge_graph", "ontology_semantic_web",
                  "learner_model", "competency_outcome"}
    for k, row in sorted(review.items()):
        require(row["source_check_confirmed"] is True and row["suggestion_shown"] is True
                and row["entry_mode"] == "applied" and row["selected_option"], k + " form")
        require(row["options_available"] in (1, 2), k + " options")
        require(all(row[f].strip() for f in ("actor", "action", "locator", "basis", "notes")),
                k + " source evidence")
        source = row["source_sha256"]
        require(len(source) == 64 and all(c in "0123456789abcdef" for c in source), k)
        if k == "S168":
            require(row["source_format"] == "html" and
                    sources[k]["analysis_form"] == "chapter_html", k + " chapter")
        else:
            require(row["source_format"] == "pdf" and source == papers[k]["source_pdf_sha256"],
                    k + " PDF digest")
        info = row["roles"]
        require(set(info) == categories, k + " five categories")
        require(all(x["role"] in {"input", "both", "output", "inactive", "unclear"}
                    and x["test"] in {"yes", "no"} for x in info.values()), k + " roles")
        active[k] = {c for c, x in info.items() if x["role"] in {"input", "both", "output"}}
        tested[k] = {c for c, x in info.items() if x["test"] == "yes"}
        same[k] = set()
        require(tested[k] <= active[k] and tested[k] == {m["category"] for m in row["measures"]},
                k + " measures")
        if len(active[k]) > 1:
            require(row["linkage"] == "all_linked", k + " common action")
            shared.add(k)
            if all(info[c]["role"] in {"input", "both"} for c in active[k]):
                inputs.add(k)
        else:
            require(len(active[k]) == 1 and row["linkage"] == "single", k + " single category")
        seen = set()
        for m in row["measures"]:
            require(m["type"] in {"output", "comparison", "representation", "fidelity"} and
                    m["relation"] in {"same_action", "intermediate", "downstream", "other_task", "unclear"}
                    and all(m[x].strip() for x in ("endpoint", "location", "reason")), k + " evidence")
            key = (m["category"], m["endpoint"])
            require(key not in seen, k + " duplicate measure")
            seen.add(key)
            stats[m["relation"]] += 1
            if m["relation"] == "same_action":
                same[k].add(m["category"])
                if m["type"] == "comparison":
                    compared.add(k)
    require(sum(row["options_available"] == 2 for row in review.values()) == 15, "Alternatives")
    require(stats == {"same_action": 23, "intermediate": 16, "downstream": 9,
                      "other_task": 4, "unclear": 1}, "53 measure records")
    require(group - shared == {"S168"} and input0 == inputs == group - {"S168", "S089"},
            "Matched set")
    require({k for k in group if active[k] != active0[k]} == {"S013", "S168"}
            and active["S013"] == active0["S013"] | {"competency_outcome"}
            and active["S168"] == {"learner_model"}, "Category boundaries")
    require({k for k in group if review[k]["action"] != roles[k]["action"]} == {"S077"},
            "Discussion response")
    require(review["S055"]["roles"]["learner_model"]["role"] == "both", "State update")
    require(all(tested0[k] <= tested[k] and same0[k] <= same[k] for k in group), "Lost evidence")
    added = {k for k in group if tested0[k] != tested[k]}
    require(added == {"S008", "S024", "S027", "S038"} and
            all(tested[k] - tested0[k] == {"learner_model"} for k in added), "Learner fit")
    require({k for k in group if same0[k] != same[k]} == added - {"S027"}, "Quiz mode")
    require({k for k in shared if same[k] == active[k]} == {"S024", "S032"} and
            {k for k in shared if tested[k] == active[k]} == {"S024", "S027", "S032", "S127"},
            "Complete coverage")
    require({k for k in group if same0[k]} == {k for k in group if same[k]}, "Same papers")
    require(compared == compared0 == {"S008", "S031", "S032", "S126", "S134"}
            and compared <= inputs, "Comparisons measuring the action")
    require(sum(bool(tested[k]) and not same[k] for k in inputs) == 15, "Other evidence only")
    results = [summary(group, active0, tested0, same0), summary(shared, active, tested, same),
               summary(input0, active0, tested0, same0), summary(inputs, active, tested, same)]
    require(results == [(40, 30, 2, 15, 1), (39, 29, 4, 14, 2),
                        (38, 28, 2, 13, 1), (38, 28, 4, 13, 2)], "Appendix B")
    # Apply the alternative choice of action to all four course question systems.
    # In S134, two ranking outcomes precede the answer and two fidelity checks
    # now assess it. The published alternative file covers the original outcomes.
    qa = {"S134", "S135", "S144", "S145"}
    answer = {k for k in inputs - qa if same[k]}
    for k in qa:
        for m in review[k]["measures"]:
            if (k == "S134" and m["type"] == "fidelity") or (
                    k in {"S135", "S145"} and m["relation"] == "downstream"):
                answer.add(k)
    require(answer == {k for k in inputs if same[k]} | {"S135", "S145"} and len(answer) == 15,
            "Choosing the generated answer")
    require(same["S038"] == {"competency_outcome", "learner_model"}, "Personalization rating")
    print("Source checks", len(group), "measure records", sum(stats.values()), dict(stats))
    print("Papers, any across tasks, all across tasks, any on action, all on action")
    for label, result in zip(("Survey", "Source check", "Survey inputs", "Checked inputs"), results):
        print(label, *result)
    print("Action comparisons", sorted(compared), "Answer alternative", len(answer), "of", len(inputs))


if __name__ == "__main__":
    main()
