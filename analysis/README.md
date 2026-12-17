# Reproducing the survey

Run the commands below from the root of Online Resource 2 with Python 3.9 or later. Figure rendering also requires ReportLab. The analyses read local files and require no private worksheets or source PDFs.

## Inputs

[Survey coding](../data/survey_coding.csv) defines the population. Use `study_id` to link it to [evidence](../data/evidence.json), [technical tests](../data/survey_tests.csv) and [assessment conditions](../data/survey_assessments.csv). Count distinct papers when aggregating multiple test or assessment rows. [Purpose definitions](../data/purpose_rules.json) specify the educational categories. The [selection records](../methodology/search_strategy.md) document Figure 1.

~~~python
from analysis.dataset import Survey

survey = Survey()
print(len(survey.ids))                       # 242 included papers
print(len(survey.technical))                 # 156 with technical outcomes
print(len(survey.outcome["human_learning"])) # 61 with assessment results
print(len(survey.reported))                  # 101 reported outcome records
~~~

## Verify the results

~~~sh
python analysis/reconcile.py
python analysis/survey_tables.py
python analysis/check_sensitivity.py
python analysis/reproduce_counts.py
python analysis/derive.py --output grounding_results.json
~~~

The first command verifies the selection flow against included identifiers. The second checks the four derived tables for [overall results](../data/survey_counts.csv), [grounding inputs](../data/survey_inputs.csv), [architecture](../data/survey_architecture.csv) and [coverage](../data/survey_coverage.csv). The third compares decision coverage under both learner-profile rules, repeats the counts without the three papers whose codes the author confirmed separately and without all nine focused inclusions, checks the effect of including R00566 or R01216 separately, omits four examples with incomplete joint-use evidence and calculates the effect of counting the five separately selected tutoring studies. It also checks the 38 matched tasks in Appendix B. The fourth checks the [manuscript counts](manuscript_counts.csv) and co-occurrences. The final command writes a detailed analysis by grounding mechanism, coordination, educational purpose and evidence type.

To regenerate derived files after editing the inputs, run `python analysis/reconcile.py --write`, then `python analysis/survey_tables.py --write`. Inspect the results of `python analysis/reproduce_counts.py --output counts.csv` before updating the published counts.

## Figures and VOSviewer

~~~sh
python analysis/make_figures.py --output figures
python analysis/make_figures.py --output figures --check
python analysis/vos_build.py --output maps
~~~

The rendering script produces Figures 1, 2, 3, 7, 8, 9, 10, 12 and 13. The remaining figures are conceptual illustrations. In VOSviewer, open `maps/architecture/age_final_vosviewer.json` or `maps/purpose/pge_final_vosviewer.json`. These correspond to the [architecture](../visualization/age/age_final_vosviewer.json) and [purpose](../visualization/pge/pge_final_vosviewer.json) maps. Each link counts distinct papers sharing two categories across dimensions. The print previews use a minimum link strength of five and fixed coordinates. A link can connect categories used in different tasks within a paper.
