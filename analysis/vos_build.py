"""Recalculate the two VOSviewer maps from the final KAIS data (standard library)."""
import argparse
import json
import csv
from itertools import combinations
from pathlib import Path
from dataset import DATA, HERE, FEATURES, MECHANISMS, OUTCOMES, PURPOSES, Survey, read_csv, write_csv
from network import network

ARCH = (
    "Dialogue", "Retrieval feature", "Structured knowledge", "Learner or task state",
    "Planning", "Tool use", "Agent coordination",
)
GROUND = ("Resource retrieval", "Knowledge graph", "Ontology", "Learner model", "Objectives / criteria")
EVAL = ("Technical output", "Perceptions / usability", "Assisted work", "Knowledge / skills", "Teacher workflow")
A_DESC = (
    "Dialogue with a user", "External resource retrieval in the architecture",
    "Structured representation of domain knowledge", "Representation of learner or task state",
    "Planning a sequence of actions", "Use of external tools", "Coordination among multiple agents",
)
G_DESC = (
    "Selection of external resources for the current task", "Knowledge graph",
    "Ontology or Semantic Web technology", "Learner model or knowledge tracing",
    "Educational objectives, assessment criteria or competencies",
)
E_DESC = (
    "Technical outcome", "User perceptions or usability", "Assisted task performance",
    "Knowledge or skill assessment with a reported result, including assisted work and null results",
    "Teacher workflow",
)

THRESHOLD = 5


def write_table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        csv.writer(stream, delimiter="\t", lineterminator="\n").writerows(rows)


def outcome_counts(d, first):
    """Look up outcomes and level-5 tests in the same paper for each A-G pair."""
    for feature in FEATURES:
        for mechanism in MECHANISMS:
            pair = first[feature] & d.operational[mechanism]
            for outcome in OUTCOMES:
                shared = pair & d.outcome[outcome]
                tested = shared & d.direct[mechanism]
                yield dict(architecture=feature, grounding=mechanism, outcome=outcome,
                           pair_count=len(pair), outcome_count=len(shared),
                           direct_test_count=len(tested),
                           outcome_ids="|".join(sorted(shared)),
                           direct_test_ids="|".join(sorted(tested)))


def map_records(d, kind):
    """Build both editable maps and Figure 13 from the same memberships."""
    if kind not in {"age", "pge"}:
        raise ValueError(f"Unknown map {kind}")
    age = kind == "age"
    if age:
        first = {k: {i for i in d.ids if d.context[i][k]["value"] == "yes"} for k in FEATURES}
        first_keys = FEATURES
        names = list(ARCH)
        defs = [v + ". The paper describes the feature. This includes proposed designs." for v in A_DESC]
    else:
        first, first_keys = d.purpose, PURPOSES
        names = [r["label"][3:] for r in read_csv(HERE / "network_layout.csv")[:7]]
        defs = [d.rules[k]["rule"] for k in first_keys]
    keys = first_keys + MECHANISMS + OUTCOMES
    groups = {**first, **d.operational, **d.outcome}
    dims = (["Architecture" if age else "Purpose"] * 7 + ["Grounding"] * 5 + ["Evaluation"] * 5)
    names += list(GROUND) + list(EVAL)
    defs += [v + ". Used or directly tested (level 4 or 5)." for v in G_DESC]
    defs += [v + ". This outcome can overlap other outcomes." for v in E_DESC]
    layout = read_csv(HERE / ("age_layout.csv" if age else "network_layout.csv"))
    coords = {int(r["id" if age else "node_id"]): (float(r["x"]), float(r["y"])) for r in layout}
    if set(coords) != set(range(1,18)):
        raise ValueError("Check number of layout coordinates")
    nodes = []
    for i,k in enumerate(keys, 1):
        dim = dims[i-1]
        name = dim[0] + ": " + names[i-1]
        nodes.append(dict(id=i,code=k,dimension=dim,label=name,papers=len(groups[k]),
                          definition=defs[i-1],paper_ids="|".join(sorted(groups[k]))))
    edges = []
    for x,y in combinations(nodes,2):
        if x["dimension"] == y["dimension"]:
            continue
        overlap = groups[x["code"]] & groups[y["code"]]
        if overlap:
            edges.append(dict(source_id=x["id"], target_id=y["id"], source=x["label"], target=y["label"],
                              shared_papers=len(overlap), paper_ids="|".join(sorted(overlap))))
    if not age:
        reference, links = network(d)
        assert [x["paper_ids"] for x in nodes] == [x["paper_ids"] for x in reference]
        assert [(a["source_id"],a["target_id"],a["shared_papers"]) for a in edges] == [
            (int(a["source_node_id"]),int(a["target_node_id"]),int(a["shared_papers"])) for a in links]
    links = [dict(source_id=e["source_id"],target_id=e["target_id"],strength=e["shared_papers"])
             for e in edges]
    items = []
    for n in nodes:
        i = n["id"]
        strengths = [e["strength"] for e in links if i in (e["source_id"],e["target_id"])]
        weights = {"Links":len(strengths), "Total link strength":sum(strengths), "Papers":n["papers"]}
        description = n["definition"] + " Papers: " + n["paper_ids"].replace("|",", ")
        x, y = coords[i]
        items.append(dict(id=i, label=n["label"], description=description, x=x, y=y,
                          cluster=1 + (i>7) + (i>12), weights=weights))
    return nodes, edges, {"network":{"items":items, "links":links}}


def build(d, folder, kind):
    folder.mkdir(exist_ok=True, parents=True)
    nodes, edges, document = map_records(d, kind)
    if kind == "age":
        first = {k: {i for i in d.ids if d.context[i][k]["value"] == "yes"} for k in FEATURES}
        write_csv(folder / "age_outcomes.csv", list(outcome_counts(d, first)))
    write_csv(folder/"nodes.csv",nodes)
    write_csv(folder/"edges.csv",edges)
    (folder / f"{kind}_final_vosviewer.json").write_text(
        json.dumps(document,ensure_ascii=False,indent=2) + "\n", encoding="utf-8")
    rows = [["id","label","description","x","y","cluster","weight<Links>",
             "weight<Total link strength>","weight<Papers>"]]
    for item in document["network"]["items"]:
        rows.append([item[k] for k in ("id","label","description","x","y","cluster")] +
                    [item["weights"][k] for k in ("Links","Total link strength","Papers")])
    write_table(folder / f"{kind}_items.txt", rows)
    write_table(folder / f"{kind}_network.txt",
                [(e["source_id"],e["target_id"],e["shared_papers"]) for e in edges])
    # The companion layout provides the same three dimension colours for both maps.
    layout_rows = read_csv(HERE / "network_layout.csv")
    palette = sorted({tuple(int(row[k]) for k in ("dimension_code", "color_red", "color_green", "color_blue"))
                      for row in layout_rows})
    if [row[0] for row in palette] != [1, 2, 3]:
        raise ValueError("Expected one colour per dimension")
    write_table(folder / "dimension_colors.txt", [["cluster", "red", "green", "blue"], *palette])
    shown = sum(e["shared_papers"] >= THRESHOLD for e in edges)
    print(f"{kind}: {len(nodes)} items, {len(edges)} links, {shown} links at {THRESHOLD} or more papers")
    return nodes,edges

if __name__ == "__main__":
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument("--data",type=Path,default=DATA)
    arg.add_argument("--output",type=Path,default=Path("vosviewer"))
    args=arg.parse_args()
    survey=Survey(args.data, full=True)
    build(survey,args.output/"architecture","age")
    build(survey,args.output/"purpose","pge")
