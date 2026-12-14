# Reproducing the survey

Run these commands from the root of the data repository with Python 3.9 or later. The scripts use the standard library and run offline.

```sh
python analysis/reproduce_counts.py
python analysis/derive.py data --output grounding_results.json
```

The first command validates the paper identifiers, levels, purpose assignments, test classifications, assessment and workflow records, then compares the recalculated counts with `analysis/manuscript_counts.csv`. It also verifies node membership and all cross-dimension links in `visualization/`. The second command writes the detailed comparisons with contributing paper IDs.

To generate fresh files without using the supplied counts, nodes or links as inputs, run

```sh
python analysis/reproduce_counts.py --output reproduced/counts.csv --network-output reproduced/visualization
python analysis/derive.py data --output reproduced/grounding_results.json
```

These commands replace files at the specified destinations. Use `--data PATH` on the first script and a positional folder on the second to select another data directory with the same schema.

## Reading the results

Each count row gives the numerator, denominator and percentage to one decimal place. The percentage is blank when there is no denominator or it is zero. Categories can overlap. A count of assessment findings includes assisted products and null results.

| Question | Count group or JSON path |
| --- | --- |
| What evidence and procedures are documented? | `coverage`, `extraction_status`, `primary_design`, `architecture:*`, `grounding:*` |
| Which papers contribute to each technical comparison? | `overall → with_technical_output → target_of_direct_evaluation` |
| Which tests address which mechanisms? | `technical_tests:*` in the CSV and `overall → with_technical_output → by_mechanism_and_test_type` in JSON |
| Do technical evaluations cover all mechanisms used together? | `overall → with_technical_output → two_or_more_types_at_4_or_5` |
| Which papers use both retrieval and a graph? | `overall → all_papers → retrieval_and_graph`. Select `with_technical_output` for the technical subset. |
| How do technical comparisons vary across overlapping purposes or coordination categories? | `by_purpose` and `by_multi_agent_coordination` |
| Which criteria are documented? | `criterion_type`, `criterion_type_among_documented`, `criterion_type:*` |
| How were conditions counted? | `assessment:*` counts distinct papers within each category. `reported_assessment_records:*` counts findings with reported results. One paper can have several conditions. |
| Which papers have workflow evidence? | `teacher_workflow_*` groups and `data/teacher_workflow.json` |
| Which papers were omitted in each sensitivity analysis? | `sensitivity → [sample] → excluded_ids` |

### Units and coverage

Each mechanism has one recorded level per paper. Levels 4 and 5 indicate use or direct testing. Only level 5 counts as direct testing. Unclear levels remain unresolved. The technical outcome code applies to the whole paper. The test-type analysis uses only technical papers because the mechanism audit covers all their operational pairs. Extra audit rows for other papers are checked for consistency and excluded from those technical counts.

Each paper–mechanism pair has one test category. A paper can contribute to several test categories when it has multiple mechanisms. The `none` category in the pair table means that a specific mechanism had no direct test. A different mechanism in the same paper may have a direct test. In the multiple-mechanism comparison, `all`, `partial` and `none` are mutually exclusive paper counts. The `comparison` category requires a component comparison. Other direct tests can concern outputs, representation or fidelity.

### Sensitivity analyses

All analyses keep the current codes for retained papers. Each starts from the full set and uses one of the following restrictions.

* `excluding_explicit_preprints` removes only papers marked `explicit_preprint` in the supplied bibliographic records.
* `one_paper_per_family` retains the smallest numerical paper ID in each named family and all papers without family codes. ID order serves as a reproducible tie-breaker. It has no chronological meaning.
* `original_papers` removes records with the new AI extraction status.
* `original_excluding_preexisting_pending` also removes original papers marked pending for which no level changed in the current mechanism audit.
* `original_excluding_pending_grounding_updates` removes all original papers with pending grounding updates as well as all new records.

These checks change sample membership. They do not provide independent validation of coding or establish participant independence.

### Online network

The node positions and colours in `network_layout.csv` are fixed at the coordinates of the earlier VOSviewer map (repository version 1.0.1). Recalculation changes node memberships and link weights only. The coordinates carry no quantitative interpretation for this corpus. Each node represents an educational purpose, a grounding mechanism at level 4 or 5, or a coded outcome. An edge connects nodes from different dimensions when they share at least one paper. The edge weight is the size of that intersection, with each paper counted once. All positive links are retained. The console also reports the number shared by at least five papers.

### Selection and figures

Run python analysis/check_selection.py to check the screening joins, query positions, selection routes, source version records and classifications of the component comparisons.

For the publication, grounding, mechanism, assessment and purpose figures, install ReportLab and run the following commands. The manuscript graphics were created with ReportLab 5.0.1 and the fonts distributed with it.

~~~sh
python -m pip install reportlab==5.0.1
python analysis/make_figures.py --output figures
python analysis/make_figures.py --output figures --check
~~~

The other scripts use only Python's standard library.
