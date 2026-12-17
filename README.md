# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

**Version 3.4.0**

[Paper summaries](supplementary/paper_summaries.pdf) | [Figure 1](supplementary/Figure_1_selection.pdf) | [Survey data](data/survey_coding.csv) | [Evidence](data/evidence.json) | [Analysis code](analysis/README.md)

[Online Resource 1 (PDF)](https://github.com/lengocluyen/educational-ai-agents-survey/releases/download/v3.4.0/ESM_1.pdf) | [Online Resource 2 (ZIP)](https://github.com/lengocluyen/educational-ai-agents-survey/releases/download/v3.4.0/ESM_2.zip)

The [survey dataset](data/survey_coding.csv) contains **258 papers** published or posted between 1 January 2019 and 30 June 2026. Each row describes one paper, its source, the educational purpose, the architecture, the grounding mechanisms and the evaluation. The five [instructional comparisons](methodology/external_cases.csv) form a separate outcome-selected set.

**Main finding.** Of the 53 papers that specified how all active inputs informed one educational decision, 16 tested the use of at least one input at that decision. Five measured how changing a component affected the decision output. None of the five measured learner performance under the same comparison.

**Verification status.** An author checked the pharmacy simulation (R00053) and the campus information service (R00175) against the full papers and accepted both sets of codes. The 13 papers included from the [110-record check](methodology/screening.csv) received AI-assisted full-text classifications without a separate author check. They are R00237, R00344, R00366, R00427, R00465, R00484, R00594, R00747, R00754, R00846, R00853, R00862, R00995. The field `verification_status` identifies them in the data. Excluding them gives 16 of 50 decisions tested and five component comparisons, compared with 16 of 53 and five in the full survey.

Use `study_id` to link a paper to its evidence. The same identifiers appear in Online Resource 1. The identifiers have no analytical meaning.

| Research material | Contents |
| --- | --- |
| [Coding guide](methodology/coding_guide.md) and [decision rules](methodology/action_rules.md) | Definitions and examples for the Architecture–Grounding–Evaluation framework |
| [Selection](methodology/search_strategy.md) and [report index](data/selection_flow.csv) | Eligibility criteria and the records behind Figure 1 |
| [Evidence by paper](data/evidence.json) | Source notes for all 258 papers, including 85 decision traces, 68 appraisals and 15 teacher workflow accounts |
| [Technical tests](data/survey_tests.csv) | 295 active paper–mechanism pairs across 150 technical papers |
| [Component comparisons](data/independent_variation.csv) | Evidence for separate variation of the mechanism in 42 paper–mechanism pairs, with source locations |
| [Assessment conditions](data/survey_assessments.csv) | 105 records, of which 102 describe results in 62 papers |
| [Survey counts](data/survey_counts.csv) and [input-level results](data/survey_inputs.csv) | Main results and the selection checks in Appendix B |
| [Architecture](data/survey_architecture.csv) and [evaluation coverage](data/survey_coverage.csv) | Decision tests by coordination status and by evidence requirement |
| [Architecture map](visualization/age/age_final_vosviewer.json) and [purpose map](visualization/pge/pge_final_vosviewer.json) | VOSviewer networks for the same 258 papers |

## Reproduction

Run `python analysis/reproduce_counts.py` from the directory containing this file to verify the counts and network. The [analysis instructions](analysis/README.md) cover the figures, maps and sensitivity analyses.
