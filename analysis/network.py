"""Rebuild cross-dimension counts at a fixed layout. No layout is fitted here."""

from itertools import combinations
from dataset import HERE, MECHANISMS, OUTCOMES, PURPOSES, read_csv, write_csv


THRESHOLD = 5


def network(d):
    layout = read_csv(HERE / "network_layout.csv")
    if [r["code"] for r in layout] != list(PURPOSES + MECHANISMS + OUTCOMES):
        raise ValueError("Check layout order and node codes")
    members = {**d.purpose, **d.operational, **d.outcome}
    nodes = []
    node_ids = {}
    for index, row in enumerate(layout, 1):
        key = row.pop("code")
        if row["node_id"] != str(index):
            raise ValueError(f"{key}: node index mismatch")
        if key in d.purpose:
            dimension = "Purpose"
            definition = d.rules[key]["rule"]
        elif key in d.operational:
            dimension = "Grounding"
            definition = f"{key}. Level 4 or 5."
        else:
            dimension = "Evaluation"
            definition = f"{key}. Overlapping outcome category."
        if row["dimension"] != dimension:
            raise ValueError(f"{key}: node dimension mismatch")
        node_ids[row["node_id"]] = members[key]
        row.update(definition=definition, paper_ids="|".join(sorted(members[key])))
        nodes.append(row)
    edges = []
    for a, b in combinations(nodes, 2):
        if a["dimension"] == b["dimension"]:
            continue
        shared = node_ids[a["node_id"]] & node_ids[b["node_id"]]
        if shared:
            edges.append(dict(source_node_id=a["node_id"], target_node_id=b["node_id"],
                              shared_papers=str(len(shared))))
    return nodes, edges


def check_or_build(d, folder, write=False):
    nodes, edges = network(d)
    for name, rows in (("vosviewer_nodes", nodes), ("vosviewer_edges", edges)):
        path = folder / f"{name}.csv"
        if write:
            write_csv(path, rows)
        elif read_csv(path) != rows:
            raise ValueError(f"{path}: generated and supplied network differ")
    action = "Wrote" if write else "Verified"
    print(f"{action} {len(nodes)} nodes and {len(edges)} links, "
          f"including {sum(int(row['shared_papers']) >= THRESHOLD for row in edges)} "
          f"shared by at least {THRESHOLD} papers.")
