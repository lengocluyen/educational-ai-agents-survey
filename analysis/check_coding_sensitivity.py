"""Reproduce the alternative coding rules in Appendix B from the survey data.
Run with standard Python 3. No edits to data or reviewer decisions.
"""
import csv
import json
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def rows(relative):
    with (ROOT / relative).open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))

papers = {
    p["study_id"]: p for p in json.loads(
        (ROOT / "data/review_extraction.json").read_text(encoding="utf-8-sig")
    )
}
routes = {r["report_id"]: r["selection_route"]
          for r in rows("methodology/selection_records.csv") if r["disposition"] == "included"}
assert set(papers) == set(routes)
current = {s: p["grounding_levels"] for s, p in papers.items()}
technical = {s for s,p in papers.items() if "technical_output" in p["outcome_type"]}
earlier = {s: dict(levels) for s,levels in current.items()}
changes = []
representations = set()
tests = {}
for r in rows("data/mechanism_audit.csv"):
    s, m = r["study_id"], r["mechanism"]
    assert current[s][m] == int(r["level"]) and (s,m) not in tests
    tests[s,m] = r["test_type"]
    if r["test_type"] == "representation":
        representations.add((s,m))
    if routes[s] == "archived" and r["old_level"] and r["old_level"] != r["level"]:
        earlier[s][m] = None if r["old_level"] == "U" else int(r["old_level"])
        changes.append((s,m))

def classify(levels, exclude=frozenset(), paper_ids=technical):
    result = {}
    for s in sorted(paper_ids):
        active = {m for m,x in levels[s].items() if x in (4,5)}
        if len(active) < 2:
            continue
        direct = {m for m in active if levels[s][m] == 5 and (s,m) not in exclude}
        result[s] = "all" if direct == active else "some" if direct else "none"
    return result

def summarize(title, result):
    counts = Counter(result.values())
    print(title, len(result), "papers. None, some, all", *(counts[k] for k in ("none","some","all")))

def compare(title, left, right):
    print(title)
    for s in sorted(set(left) | set(right)):
        if left.get(s) != right.get(s):
            print(s, left.get(s, "outside subset"), "->", right.get(s, "outside subset"))

base, old, strict = classify(current), classify(earlier), classify(current, representations)
print(len(changes), "changed codes across", len({s for s,m in changes}), "initial papers")
summarize("Main", base)
summarize("Earlier levels", old)
summarize("Without representation-only tests", strict)
compare("Changes from earlier levels to current levels", old, base)
compare("Changes from main to stricter test definition", base, strict)
for selected in ({"archived"}, {"title_recheck","openalex"}):
    ids = {s for s,route in routes.items() if route in selected}
    n = sum(current[s]["document_retrieval"] in (4,5) for s in ids)
    print("Retrieval", sorted(selected), n, "of", len(ids))
print("All mechanisms tested in the main analysis", *[s for s,v in base.items() if v == "all"])

# Where graph and ontology both operated, treat them as one mechanism.
merged = {sid: dict(row) for sid,row in current.items()}
joint = set()
for sid,row in merged.items():
    if row["knowledge_graph"] in (4,5) and row["ontology_semantic_web"] in (4,5):
        row["knowledge_graph"] = max(row["knowledge_graph"], row.pop("ontology_semantic_web"))
        joint.add(sid)
combined = classify(merged)
print("Joint use in technical papers", *sorted(joint & technical))
summarize("Graph and ontology counted together", combined)
compare("Changes when counting graph and ontology together", base, combined)
assert Counter(base.values()) == {"none":18, "some":34, "all":2}
assert Counter(old.values()) == {"none":25, "some":26, "all":2}
assert Counter(strict.values()) == {"none":25, "some":28, "all":1}
assert Counter(combined.values()) == {"none":18, "some":33, "all":3}
assert set(base)==set(combined) and {i for i in base if base[i]!=combined[i]}=={"S145"}

# Restore the two earlier learner-model judgments. Keep S167 in both analyses.
reverted = {s:dict(x) for s,x in current.items()}
previous_technical = set(technical)
for change in rows("data/post_review_changes.csv"):
    sid, field = change["study_id"], change["field"]
    if field == "learner_model":
        assert reverted[sid][field] == int(change["analysis_value"])
        reverted[sid][field] = int(change["first_review_value"])
    elif field == "technical_output":
        assert change["first_review_value"] == "no" and sid in previous_technical
        previous_technical.remove(sid)
assert classify(reverted, paper_ids=previous_technical) == base
certain = {s: v for s,v in base.items() if None not in current[s].values()}
assert Counter(certain.values()) == {"none":13, "some":32, "all":1}
summarize("No uncertain codes", certain)
print("Reverting S050 and S117 leaves coverage unchanged.")
