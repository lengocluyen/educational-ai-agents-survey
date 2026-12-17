# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

**Version 3.2.0**

[Paper summaries](supplementary/paper_summaries.pdf) | [Figure 1](supplementary/Figure_1_selection.pdf) | [Survey data](data/survey_coding.csv) | [Evidence](data/evidence.json) | [Analysis code](analysis/README.md)

The [survey dataset](data/survey_coding.csv) contains **233 papers** published or posted between 1 January 2019 and 30 June 2026. Each row describes one paper, its source, the educational purpose, the architecture, the grounding mechanisms and the evaluation. The five [instructional comparisons](methodology/external_cases.csv) are outside the survey.

Use `study_id` to link a paper to its evidence. The same identifiers appear in Online Resource 1. The identifiers have no analytical meaning.

| Research material | Contents |
| --- | --- |
| [Coding guide](methodology/coding_guide.md) and [decision rules](methodology/action_rules.md) | Definitions and examples for the Architecture–Grounding–Evaluation framework |
| [Selection](methodology/search_strategy.md) and [report index](data/selection_flow.csv) | Eligibility criteria and the records behind Figure 1 |
| [Evidence by paper](data/evidence.json) | Source notes for all 233 papers, including 74 decision traces, 63 appraisals and 15 teacher workflow accounts |
| [Technical tests](data/survey_tests.csv) | 264 active paper and mechanism pairs across 134 technical papers |
| [Assessment conditions](data/survey_assessments.csv) | 99 records, of which 96 describe results in 57 papers |
| [Survey counts](data/survey_counts.csv) and [input-level results](data/survey_inputs.csv) | Main results and the two selection checks in Appendix B |
| [Architecture](data/survey_architecture.csv) and [evaluation coverage](data/survey_coverage.csv) | Decision tests by coordination status and by evidence requirement |
| [Architecture map](visualization/age/age_final_vosviewer.json) and [purpose map](visualization/pge/pge_final_vosviewer.json) | VOSviewer networks for the same 233 papers |

## Reproduction

Run `python analysis/reproduce_counts.py` from the directory containing this file to verify the counts and network. The [analysis instructions](analysis/README.md) cover the figures, maps and sensitivity analyses.
