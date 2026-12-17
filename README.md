# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

**Version 3.3.0**

[Paper summaries](supplementary/paper_summaries.pdf) | [Figure 1](supplementary/Figure_1_selection.pdf) | [Survey data](data/survey_coding.csv) | [Evidence](data/evidence.json) | [Analysis code](analysis/README.md)

[Online Resource 1 (PDF)](https://github.com/lengocluyen/educational-ai-agents-survey/releases/download/v3.3.0/ESM_1.pdf) | [Online Resource 2 (ZIP)](https://github.com/lengocluyen/educational-ai-agents-survey/releases/download/v3.3.0/ESM_2.zip)

The [survey dataset](data/survey_coding.csv) contains **242 papers** published or posted between 1 January 2019 and 30 June 2026. Each row describes one paper, its source, the educational purpose, the architecture, the grounding mechanisms and the evaluation. The five [instructional comparisons](methodology/external_cases.csv) form a separate outcome-selected set.

**Verification status.** The [focused eligibility check](methodology/focused_screening.csv) covers 47 records identified through their titles. An author reviewed the 11 proposed inclusions using full texts and included nine papers. The author checked and accepted the suggested codes for all nine papers. The 36 other screening decisions have no author response in this exercise. In the main table, focused_check marks the nine inclusions. The separate_code_check field identifies the three papers whose codes the author confirmed in a follow-up check. The [eligibility sensitivity data](methodology/eligibility_sensitivity.csv) keep alternative classifications outside the main table. The [publication checks](methodology/preprint_versions.csv) give the sources consulted for 44 arXiv references.

Use `study_id` to link a paper to its evidence. The same identifiers appear in Online Resource 1. The identifiers have no analytical meaning.

| Research material | Contents |
| --- | --- |
| [Coding guide](methodology/coding_guide.md) and [decision rules](methodology/action_rules.md) | Definitions and examples for the Architecture–Grounding–Evaluation framework |
| [Selection](methodology/search_strategy.md) and [report index](data/selection_flow.csv) | Eligibility criteria and the records behind Figure 1 |
| [Evidence by paper](data/evidence.json) | Source notes for all 242 papers, including 78 decision traces, 67 appraisals and 15 teacher workflow accounts |
| [Technical tests](data/survey_tests.csv) | 275 active paper and mechanism pairs across 140 technical papers |
| [Assessment conditions](data/survey_assessments.csv) | 104 records, of which 101 describe results in 61 papers |
| [Survey counts](data/survey_counts.csv) and [input-level results](data/survey_inputs.csv) | Main results and the selection checks in Appendix B |
| [Architecture](data/survey_architecture.csv) and [evaluation coverage](data/survey_coverage.csv) | Decision tests by coordination status and by evidence requirement |
| [Architecture map](visualization/age/age_final_vosviewer.json) and [purpose map](visualization/pge/pge_final_vosviewer.json) | VOSviewer networks for the same 242 papers |

## Reproduction

Run `python analysis/reproduce_counts.py` from the directory containing this file to verify the counts and network. The [analysis instructions](analysis/README.md) cover the figures, maps and sensitivity analyses.
