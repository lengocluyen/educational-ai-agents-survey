# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

**Version 3.1.0**

[Paper summaries](supplementary/paper_summaries.pdf) | [Figure 1](supplementary/Figure_1_selection.pdf) | [Paper-level codes](data/survey_coding.csv) | [Assessment conditions](data/survey_assessments.csv) | [Analysis code](analysis/README.md)

The [paper-level codes](data/survey_coding.csv) cover 233 papers published or posted from 1 January 2019 through 30 June 2026. All 233 contribute to the analyses of educational purpose, architecture, grounding and evaluation. The [five additional tutoring studies](methodology/external_cases.csv) form a separate comparison.

## Data for the survey

| Question | Data and interpretation |
| --- | --- |
| How were papers selected? | [Figure 1 records](data/selection_flow.csv) and [search methods](methodology/search_strategy.md). The original collection contributed 213 papers, the OpenAlex searches 19 and a known-paper check one. |
| How do agents use knowledge? | [Paper-level decisions](data/expanded_papers.csv), [architecture and coordination](data/survey_architecture.csv) and [decision rules](methodology/action_rules.md). |
| What did the studies test? | [Technical tests](data/survey_tests.csv) cover 264 active paper and mechanism pairs. [Evaluation coverage](data/survey_coverage.csv) compares definitions of a test. The [sample counts](data/expanded_counts.csv) show the effects of omitting selected papers. |
| How were learners assessed? | [Assessment conditions](data/survey_assessments.csv) distinguish the task, assistance, scoring and timing. Of 99 records, 96 report a result across 57 papers. |
| What do the maps show? | The [AGE map](visualization/age/age_final_vosviewer.json) relates architecture, grounding and evaluation. The [companion map](visualization/pge/pge_final_vosviewer.json) replaces architecture with educational purpose. |

Use the paper identifier to join files. The [coding guide](methodology/coding_guide.md) explains the classifications and nine assisted source checks. The [ninth check](data/author_coding_65.json) supplies detailed coding for 65 papers already included in the survey. The earlier records for the other 168 papers remain available for provenance. The [screening history](methodology/reassessment.md) explains the two sets of identifiers.

## Reproduction

Run these checks from the directory containing this file with Python 3.9 or later.

~~~sh
python analysis/reconcile.py
python analysis/extend_coding.py
python analysis/survey_tables.py
python analysis/reproduce_counts.py
~~~

The [analysis instructions](analysis/README.md) cover regeneration of the tables, figures and VOSviewer files and reproduction of the earlier checks.

The [v3.0.0 release](https://github.com/lengocluyen/educational-ai-agents-survey/tree/v3.0.0) preserves the earlier coding and analyses.
