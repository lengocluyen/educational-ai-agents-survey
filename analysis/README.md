# Reproducing the survey

Run the commands below from the root of Online Resource 2 with Python 3.9 or later. Figure rendering also requires ReportLab. The analyses read local files and require no private worksheets or source PDFs.

## Inputs

[Survey coding](../data/survey_coding.csv) defines the population. Use `study_id` to link it to [evidence](../data/evidence.json), [technical tests](../data/survey_tests.csv) and [assessment conditions](../data/survey_assessments.csv). Count distinct papers when aggregating multiple test or assessment rows. [Purpose definitions](../data/purpose_rules.json) specify the educational categories. The [selection records](../methodology/search_strategy.md) document Figure 1.

~~~python
from analysis.dataset import Survey

survey = Survey()
print(len(survey.ids))                       # 265 included papers
print(len(survey.technical))                 # 171 with technical outcomes
print(len(survey.outcome["human_learning"])) # 63 with assessment results
print(len(survey.reported))                  # 104 reported outcome records
~~~

## Verify the results

~~~sh
python analysis/reconcile.py
python analysis/survey_tables.py
python analysis/check_sensitivity.py
python analysis/reproduce_counts.py
python analysis/derive.py --output grounding_results.json
~~~

The first two commands reconcile selection with the included identifiers and verify the four tables of [overall results](../data/survey_counts.csv), [grounding inputs](../data/survey_inputs.csv), [architecture](../data/survey_architecture.csv) and [coverage](../data/survey_coverage.csv). The third reproduces the Appendix B checks. It reports comparison counts for all technical papers and separately for papers with multiple active mechanisms. It also examines the influence of the eight papers from the stratified sample, the 13 from the check of missing screening reasons, the seven from the supplementary title filter and the transfer of learner information in S080. Each omission starts from the full sample. See [comparison evidence](../data/independent_variation.csv) and [decision rules](../methodology/action_rules.md). The fourth command verifies all [manuscript counts](manuscript_counts.csv) and network links. The final command produces results by mechanism, coordination, educational purpose and evidence type.

To regenerate derived files after editing the inputs, run `python analysis/reconcile.py --write`, then `python analysis/survey_tables.py --write`. Inspect the results of `python analysis/reproduce_counts.py --output counts.csv` before updating the published counts.

## Figures and VOSviewer

~~~sh
python analysis/make_figures.py --output figures
python analysis/make_figures.py --output figures --check
python analysis/vos_build.py --output maps
~~~

The rendering script produces Figures 1, 2, 3, 7, 8, 9, 10, 12 and 13. The remaining figures are conceptual illustrations. In VOSviewer, open `maps/architecture/age_final_vosviewer.json` or `maps/purpose/pge_final_vosviewer.json`. These correspond to the [architecture](../visualization/age/age_final_vosviewer.json) and [purpose](../visualization/pge/pge_final_vosviewer.json) maps. Each link counts distinct papers sharing two categories across dimensions. The print previews use a minimum link strength of five and fixed coordinates. A link can connect categories used in different tasks within a paper.
