# Reproducing Online Resource 2, version 3.1.0

Run the commands from the root of Online Resource 2 with Python 3.9 or later. The counts use the Python standard library. Figure rendering requires ReportLab.

## Survey data and counts

~~~sh
python analysis/reconcile.py
python analysis/extend_coding.py
python analysis/survey_tables.py
python analysis/reproduce_counts.py
python analysis/derive.py data --output grounding_results.json
~~~

The first command checks the selection and decision records. The second joins the earlier coding with the [author-confirmed records](../data/author_coding_65.json) and checks the corresponding evidence and codes. It reads only public files. The third compares the five survey tables below with the results derived from these files. The fourth checks the [manuscript counts](manuscript_counts.csv) and the network. The last command writes the detailed grounding analysis to a separate file.

| Output | Unit |
| --- | --- |
| [Survey coding](../data/survey_coding.csv) | One row per included paper, 233 in total |
| [Assessment conditions](../data/survey_assessments.csv) | One measure, condition or time point per row. Use the 96 rows with reported results to count distinct papers within each category. |
| [Technical tests](../data/survey_tests.csv) | One active grounding category per technical paper, 264 pairs across 134 papers |
| [Coverage](../data/survey_coverage.csv) | Coverage among technical papers with several inputs under alternative test and classification rules |
| [Architecture](../data/survey_architecture.csv) | Shared decisions, tests and component comparisons by coordination status |

To rebuild the source tables, use `python analysis/reconcile.py --write` followed by `python analysis/survey_tables.py --write`. To inspect counts separately, use `python analysis/reproduce_counts.py --output counts.csv`. The paper identifiers link the [selection and decision data](../data/expanded_papers.csv) to the [coding guide](../methodology/coding_guide.md).

The following example reads the public files without modifying them.

~~~python
from analysis.dataset import Survey

survey = Survey(full=True)
print(len(survey.ids))                       # 233 papers
print(len(survey.technical))                 # 150 with technical outcomes
print(len(survey.outcome["human_learning"])) # 57 with assessment results
print(len(survey.reported))                  # 96 separate outcome records
~~~

Use `Survey()` to reproduce the earlier analyses of 168 papers. In [sample counts](../data/expanded_counts.csv), `reference` and `reassessed` denote the 168 papers with S identifiers and the 65 with R identifiers. Both are included in `full`. The [input counts](../data/expanded_inputs.csv) cover the papers with a decision using every active input. The two omission analyses start from 233 independently. The 209-paper analysis omits five title checks and 19 OpenAlex additions. The 204-paper analysis omits the 29 papers checked for eligibility on form 8.

The earlier [task and decision sensitivity analysis](../data/input_sensitivity.csv) uses `full` for its own set of 168 papers. Checks of source versions, preprint status and related-paper families also use those 168 papers. The [screening history](../methodology/reassessment.md) explains how the samples were assembled.

## Earlier records and checks

The files under `methodology/baseline` preserve the evidence available for each exercise. These commands reproduce the earlier checks. The triage script reproduces the four reading groups for 899 records, and the [priority queue](../data/priority_queue.csv) records their subsequent dispositions.

~~~sh
python methodology/triage/triage.py --package . --files methodology/triage
python analysis/check_coding_sensitivity.py
python analysis/check_selection.py
python analysis/check_decision_evidence.py
python analysis/check_action_evidence.py
python analysis/check_assisted_actions.py
python analysis/check_early_exclusion_screen.py
python analysis/check_abstract_triage.py
python analysis/check_focal_actions.py
python analysis/check_expanded.py
python analysis/check_author_source.py
~~~

## Figure 13 and the companion map

Open [age_final_vosviewer.json](../visualization/age/age_final_vosviewer.json) in VOSviewer for the complete Architecture–Grounding–Evaluation (AGE) network. The [companion network](../visualization/pge/pge_final_vosviewer.json) groups papers by educational purpose in place of architecture. Both maps use all 233 papers.

Recalculate both networks with the following command.

```sh
python analysis/vos_build.py --output vosviewer
```

The `architecture` and `purpose` output folders contain the map and network inputs, dimension colours and a list of the papers in each node and link. The figures use the **Papers** weight. A paper contributes once per pair of categories across dimensions. The AGE network has 17 nodes and 95 links. Of these, 87 represent at least five papers and appear in Figure 13. The purpose network has 17 nodes and 92 links, of which 78 meet the same display threshold.

For architecture, we count each feature coded `yes`, including proposed designs. For grounding, we count use or a direct test (levels 4 and 5). For example, 115 papers describe retrieval in the architecture and 104 meet the grounding criterion for resource retrieval. The five outcome types can overlap. A link means that the same papers describe both categories. It gives no information about which mechanisms were tested.

The [outcome file](../visualization/age/age_outcomes.csv) identifies the papers reporting each combination of feature, mechanism and outcome. The `direct_test_ids` column identifies those that also tested that mechanism directly (level 5). A direct test can occur in a different experiment in the same paper. To reproduce the example in Section 4.6, filter for `multi_agent_coordination` and `learner_model`. Of the 45 papers in this pair, 36 reported technical outcomes and 11 of those tested the learner model directly. Six reported knowledge or skill results. None of the six tested the learner model directly.

We used VOSviewer 1.6.21 to position the AGE nodes using the complete network and rotated the layout to keep all labels visible. The group assignments correspond to the three AGE dimensions. We saved the coordinates in `age_layout.csv`. The purpose map uses the original positions in `network_layout.csv` from version 1.0.1. The updated paper counts and link strengths determine the weights in that map. Interpret the counts using the node and link records.

The printed map in Figure 13 uses slate blue for architecture, brown for grounding and dark green for evaluation. Labels A, G and E identify the dimensions. The interactive VOSviewer files retain their original blue, orange and teal palette. In the companion map, blue indicates educational purpose. Both maps use grey links. For print, we kept the VOSviewer layout and placed the labels beside outlined circles. The area of each circle is proportional to the number of papers in the category. The number inside is the exact count from the [node records](../visualization/age/nodes.csv). To display the original network, run the following command from the generated `architecture` folder, replacing the path to the VOSviewer JAR with the local path. Set the weight to **Papers** if needed.

```sh
java -jar "/path/to/VOSviewer.jar" -map age_items.txt -network age_network.txt -skip_clustering -cluster_colors dimension_colors.txt -min_line_strength 5 -max_n_lines 200 -max_label_length 90 -scale 1.75 -label_size_variation 0.65 -colored_lines false
```

For the companion map use the `purpose` folder, `pge_items.txt` and `pge_network.txt`, with scale 1.46 and label size variation 0.65. Both maps retain the complete link list. Set the minimum link strength to 1 to display all links.

## Figure 1 and quantitative figures

The [selection table](../data/selection_flow.csv) gives the final disposition of each report selected for full-text review from the original collection. The [search account](../methodology/search_strategy.md) explains the record links, additional sources and limits of the retrieval evidence. Run `python analysis/selection_figure.py --check` to verify this table or `python analysis/selection_figure.py --write` to regenerate it. The script uses the source ledgers and the [supplementary evidence](../methodology/selection_evidence.csv) for five archived exclusions.

Figure 2 uses `citation_year` for the 233 papers in the [survey dataset](../data/expanded_papers.csv). Figures 3, 7, 10 and 12 use the corresponding codes and assessment records for the full survey. Figure 8 starts from the 150 papers reporting technical outcomes. Figure 9 compares the 74 technical papers with multiple active categories with the corresponding groups of 62 and 64 in the 209- and 204-paper analyses.

The commands below generate and verify Figures 1, 2, 3, 7, 8, 9, 10, 12 and 13 with ReportLab and its bundled fonts. The lighter blue bar in Figure 2 identifies the partial year. Figures 7 and 10 use hatching or lighter shading for uncertain or missing information.

~~~sh
python -m pip install reportlab==5.0.1
python analysis/make_figures.py --output figures
python analysis/make_figures.py --output figures --check
~~~

The selection table can be checked or rebuilt with the Python standard library alone.
