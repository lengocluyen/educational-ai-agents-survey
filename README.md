# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

**Version 3.0.0** covers papers published or posted from 1 January 2019 through 30 June 2026.

[Paper summaries](supplementary/paper_summaries.pdf) | [Figure 1](supplementary/Figure_1_selection.pdf) | [Selection records](data/selection_flow.csv) | [Analysis code](analysis/README.md)

The [survey dataset](data/expanded_papers.csv) contains one row for each of the 233 eligible papers. It records the cited year, grounding inputs, technical tests, educational decisions and learner assessments. The 168 papers with detailed coding also support the analyses of architecture, study design, assessment conditions and the VOSviewer maps. The five tutoring studies selected for instructional comparisons are outside the 233.

In the [sample counts](data/expanded_counts.csv), `full` covers 233 papers, `reference` covers the detailed subset of 168 papers and `reassessed` covers the other 65. The [input counts](data/expanded_inputs.csv) cover the papers that trace all active inputs to one decision. Each paper can contribute to several input categories.

## Files for the paper

- The [decision rules](methodology/action_rules.md) explain how to identify the first decision using all active inputs. Source locations for the 74 technical papers with several inputs appear in the [agent trace](methodology/agent_trace.csv) for 64 papers and the [eighth form](methodology/assisted_source_check_41.json) for the other ten.
- The [verification record](data/verification_scope.csv) gives coverage by forms 7 and 8. Together they covered 41 of the 74 papers, including 30 of the 46 with a shared decision, all 14 with an input test at that decision and all four with a component comparison there. These assisted checks provide no independent agreement estimate.
- The [detailed subset](data/papers.csv), [grounding levels](data/review_extraction.json), [mechanism tests](data/mechanism_audit.csv) and [component comparisons](data/component_contrasts.csv) support the analyses requiring detailed coding. The [comparison counts](data/reference_components.csv) distinguish the 99 technical papers with at least one active category from the 54 with several. The [architecture analysis](data/architecture_decisions.csv) groups these 54 by evidence of coordination.
- The [input records](data/input_actions.csv), [counts](data/input_coverage.csv) and [sensitivity analysis](data/input_sensitivity.csv) compare the educational task with the first decision using all inputs. In `input_sensitivity.csv`, `full` means all 168 papers in the detailed subset. Of 38 papers meeting the task criterion and 35 meeting the decision criterion, 34 met both.
- Of 57 papers reporting learner scores, ten also documented a common decision. R00622 and R00305 tested an input at that decision. Their learner scores came from separate comparisons.

The file [provisional_papers.csv](data/provisional_papers.csv) lists the 29 papers assessed for eligibility on form 8. All 29 papers are included in the survey. The sensitivity analysis in Appendix B omits these papers (sensitivity_204). For R00839 and R01181 the author marked joint use of inputs as unclear. Both papers remain in the survey and outside the shared-decision count.

## Paper selection in Figure 1

The [selection table](data/selection_flow.csv) traces the 360 reports selected for full-text review in the original collection. Of these, 268 had usable full text and 213 met the criteria. The [OpenAlex searches](methodology/openalex_screening.csv) contributed 19 other papers and a known-paper check identified one programming tutor.

The [search and selection methods](methodology/search_strategy.md) explain how the recorded decisions were combined and which retrieval details are missing. The [screening records](methodology/reassessment.md) document how records were sampled for closer examination.

## Assisted source checks

The [coding guide](methodology/coding_guide.md) describes the eight checks. An author accepted all 41 proposed decisions on form 8 after reading the full texts. The first two addressed [technical outcomes and grounding](data/assisted_coding_changes.csv) and [secondary classifications](methodology/assisted_review_coverage.csv). The [third](methodology/author_review.csv), [fourth](methodology/two_paper_review.csv) and [fifth](methodology/decision_review.csv) include selection decisions, coding and learner comparisons. The [coding history](data/post_review_changes.csv) links these checks to the decisions they concerned.

The [three additional queries](methodology/coverage_queries.json) and [screening records](methodology/coverage_screen.csv) describe the separate search for [instructional comparisons](methodology/external_cases.csv).

## Reproduction

Run these commands from the repository root with Python 3.9 or later. To render the figures, install ReportLab as described in the [analysis instructions](analysis/README.md).

~~~sh
python analysis/reconcile.py
python methodology/triage/triage.py --package . --files methodology/triage
python analysis/reproduce_counts.py
python analysis/check_coding_sensitivity.py
python analysis/derive.py data --output grounding_results.json
python analysis/make_figures.py --output figures
~~~

The files under methodology/baseline preserve the decisions at the time of each exercise. Use the survey dataset for current paper-level results.

## Citation and versions

Use [CITATION.cff](CITATION.cff) to cite this version. The [previous release](https://github.com/lengocluyen/educational-ai-agents-survey/tree/v2.0.0) preserves the 166-paper dataset.
