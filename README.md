# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

**Version 3.5.1**

[Paper summaries](supplementary/paper_summaries.pdf) | [Figure 1](supplementary/Figure_1_selection.pdf) | [Survey data](data/survey_coding.csv) | [Evidence](data/evidence.json) | [Analysis code](analysis/README.md)

[Online Resource 1 (PDF)](https://github.com/lengocluyen/educational-ai-agents-survey/releases/download/v3.5.1/ESM_1.pdf) | [Online Resource 2 (ZIP)](https://github.com/lengocluyen/educational-ai-agents-survey/releases/download/v3.5.1/ESM_2.zip)

The [survey dataset](data/survey_coding.csv) contains **265 papers** published or posted between 1 January 2019 and 30 June 2026. Each row describes one paper, its source, the educational purpose, the architecture, the grounding mechanisms and the evaluation. The five [instructional comparisons](methodology/external_cases.csv) form a separate outcome-selected set.

Among the 53 papers that specified how all active inputs informed a single decision, 32 tested at least one input somewhere in the system and **15 tested an input at that decision**. Four compared resource selection methods. A fifth illustrated how two simulated learner profiles led to different answers to the same question. None of these five assessed learner performance under the same comparison.

The [sensitivity analysis](data/survey_counts.csv) examines whether the final evaluator in Hierarchical Pedagogical Oversight (S080) received learner information. The paper leaves this transfer unclear. The main analysis counts the test at the system level. Assuming the transfer occurred gives 16 of 54 papers in the row `with_inferred_hpo_transfer`. Both analyses include all 265 papers.

The [coding guide](methodology/coding_guide.md) describes how the authors checked the classifications. The `verification_status` field records the scope of verification for each paper.

Use `study_id` to link a paper to its evidence. The same identifiers appear in Online Resource 1. The identifiers have no analytical meaning.

| Research material | Contents |
| --- | --- |
| [Coding guide](methodology/coding_guide.md) and [decision rules](methodology/action_rules.md) | Definitions and examples for the Architecture–Grounding–Evaluation framework |
| [Selection](methodology/search_strategy.md) and [report index](data/selection_flow.csv) | Eligibility criteria and the records behind Figure 1 |
| [Evidence by paper](data/evidence.json) | Source notes for all 265 papers, including 86 decision traces, 69 appraisals and 15 teacher workflow accounts |
| [Technical tests](data/survey_tests.csv) | 301 active paper–mechanism pairs across 154 technical papers |
| [Component comparisons](data/independent_variation.csv) | Evidence for separate variation of the mechanism in 43 paper–mechanism pairs, with source locations |
| [Assessment conditions](data/survey_assessments.csv) | 107 records, of which 104 describe results in 63 papers |
| [Survey counts](data/survey_counts.csv) and [input-level results](data/survey_inputs.csv) | Main results and the selection checks in Appendix B |
| [Architecture](data/survey_architecture.csv) and [evaluation coverage](data/survey_coverage.csv) | Decision tests by coordination status and by evidence requirement |
| [Architecture map](visualization/age/age_final_vosviewer.json) and [purpose map](visualization/pge/pge_final_vosviewer.json) | VOSviewer networks for the same 265 papers |

## Reproduction

Run `python analysis/reproduce_counts.py` from the directory containing this file to verify the counts and network. The [analysis instructions](analysis/README.md) cover the figures, maps and sensitivity analyses.
