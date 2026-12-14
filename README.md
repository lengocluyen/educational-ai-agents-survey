# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

Version 2.0.0 covers **166 papers** from January 2019 through June 2026. It examines the knowledge educational agents use to make decisions, how researchers tested individual mechanisms and which outcomes they measured.

[Read the 166 summaries and 32 appraisals](supplementary/paper_summaries.pdf) · [Browse papers](data/papers.csv) · [Inspect screening decisions](methodology/search_strategy.md) · [Read coding rules](methodology/coding_guide.md)

## Reading the evidence

Of the 108 papers reporting technical outcomes, 52 used or tested several grounding mechanisms. Three tested all of them, 31 tested some and 18 tested none. Twelve of the 52 varied a mechanism while holding the other main components fixed. For example, S144 compares graph expansion with ordinary document retrieval and measures student knowledge. Both tutors retrieve material. The comparison addresses graph expansion, while passage relevance remains unmeasured.

The [mechanism decisions](data/mechanism_audit.csv) identify each tested operation and give source locators. The [secondary evidence](data/secondary_audit.csv) accompanies [purpose assignments](data/educational_purposes.json), [assessment conditions](data/assessment_conditions.json), [appraisals](data/assessment_appraisals.json) and [teacher workflow](data/teacher_workflow.json). Use study_id to join these records to [extraction](data/review_extraction.json) and [architecture](data/architecture_context.json).

## Coverage and verification

[Version 1.0.1](https://github.com/lengocluyen/educational-ai-agents-survey/tree/v1.0.1) preserves the initial 133 papers. This version adds 33 papers after retrieval checks, eligibility and title rechecks and two targeted OpenAlex searches. The publication cutoff is unchanged. Earlier search logs and full-text exclusion records remain incomplete. The [version inventory](methodology/versions.csv) gives candidate publication links and the correction to S118.

The initial author checks cover the original extraction of 133 papers. The additional selection decisions, 33 extractions, grounding updates and secondary classifications are AI-assisted and await separate author checks. The version is released for inspection and reproduction of the analysis. It contains no third-party full texts.

## Reproduce the results

Run from the root of this repository with Python 3.9 or later.

~~~sh
python analysis/check_selection.py
python analysis/reproduce_counts.py
python analysis/derive.py data --output grounding_results.json
~~~

The [counts](analysis/manuscript_counts.csv) include analyses excluding preprints and accounting for related systems, as well as restrictions to earlier papers. See [analysis instructions](analysis/README.md) for regeneration of counts, the five quantitative figures and network files. The network layout uses earlier coordinates. Only membership and weights were recomputed.

Please cite this version using [CITATION.cff](CITATION.cff).
