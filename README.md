# A systematic survey of knowledge grounding in educational AI agents

**Ngọc Luyện Lê · Marie-Hélène Abel · Bertrand Laforge**

This repository contains the review data and analysis code for **133 papers** on educational AI agents published from January 2019 through June 2026. It examines which knowledge an agent uses to make a decision and which part of that decision the evaluation tests.

[Supplementary PDF with 133 paper summaries and 29 appraisals](supplementary/paper_summaries.pdf) · [Browse the 133 papers](data/papers.csv) · [Read the coding guide](methodology/coding_guide.md) · [Inspect the selection records](methodology/search_strategy.md)

## An example from the survey

An agent might retrieve an exercise and use a graph to check its prerequisites. An experiment that removes the graph tells us about the graph. The choice of exercise may still depend on the retrieval method. The Architecture–Grounding–Evaluation (AGE) analysis tracks those two questions separately.

Of 81 papers with technical outcomes, 65 used or tested at least one grounding mechanism. The table shows which mechanism the authors evaluated in each group.

| Grounding type | Used or tested | This type tested | Only other types tested | No type tested directly |
| --- | ---: | ---: | ---: | ---: |
| External resource retrieval | 37 | 3 | 6 | 28 |
| Knowledge graph | 17 | 5 | 2 | 10 |
| Ontology or Semantic Web | 5 | 0 | 2 | 3 |
| Learner model | 26 | 7 | 4 | 15 |
| Objectives, assessment criteria and competencies | 40 | 13 | 5 | 22 |

The last three columns partition each row. A paper can contribute to several rows. A direct test can assess consistency with a source, agreement with reference marks, a prediction or the effect of removing a component. Each supports a different conclusion. In particular, testing agreement with a reference leaves the causal contribution of the component open.

## Reproduce the results

Use Python 3.9 or later from the repository root. Both scripts run offline with the standard library.

```sh
python analysis/reproduce_counts.py
python analysis/derive.py data --output grounding_results.json
```

The first command recomputes 240 entries in [the counts table](analysis/manuscript_counts.csv) and checks the paper memberships of the 17 network nodes and all 89 links. To write the counts to a new file, run `python analysis/reproduce_counts.py --output reproduced.csv`.

The second command produces the grounding comparisons and the contributing paper identifiers. Open `grounding_results.json` and follow these keys.

| Question | Where to look |
| --- | --- |
| Which papers contribute to each cell above? | `overall → with_technical_output → target_of_direct_evaluation` |
| Which papers combine resource retrieval and a graph? | `overall → all_papers → retrieval_and_graph` |
| Which technical evaluations describe multi-agent coordination? | `by_multi_agent_coordination → yes → with_technical_output` |
| How do the counts change if four papers with pending criteria codes are omitted? | `sensitivity_excluding_pending_grounding_updates` |

## Find a paper and its evidence

To find a paper cited in the survey, search for its title or DOI in the [paper list](data/papers.csv). Use its `study_id` (S001–S133) to find the corresponding [summary](supplementary/paper_summaries.pdf) and extraction records. For example, GraphMASAL is S008. The survey and the PDF have separate numbered reference lists. The `bibkey` field is the LaTeX citation key.

| File | Contents |
| --- | --- |
| [Supplementary PDF](supplementary/paper_summaries.pdf) | Summaries of all 133 papers with source pages, references and six-domain appraisals for 29 papers |
| [Paper list](data/papers.csv) | Cited versions, identifiers, source checksums and related papers |
| [Extraction records](data/review_extraction.json) | Study designs, findings, grounding, limitations and source pages |
| [Architecture and context](data/architecture_context.json) | Features, implementation status, audience and learner state |
| [Educational purposes](data/educational_purposes.json) | Seven overlapping groups and six uncertain assignments |
| [Assessment appraisals](data/assessment_appraisals.json) | Six appraisal domains for 29 papers |
| [Assessment conditions](data/assessment_conditions.json) | AI access, scoring and timing for assessments in 23 papers |
| [Teacher workflow](data/teacher_workflow.json) | Measures, teaching actions and limitations in ten papers |
| [Paper selection](methodology/selection_records.csv) | Available decisions, reasons and retrieval status for 205 distinct papers |
| [Network nodes](visualization/vosviewer_nodes.csv) and [links](visualization/vosviewer_edges.csv) | VOSviewer positions, category memberships and numbers of shared papers |

## Scope and checking

The unit is the paper. Related papers can describe the same system or participants. Eligibility ends on 30 June 2026. The [search documentation](methodology/search_strategy.md) explains the differences between recorded totals and identifiable decisions. The public data exclude article full texts, bulk search exports and third-party abstracts.

The [coding guide](methodology/coding_guide.md) describes the author checks, AI assistance and secondary classifications. Four criteria assignments await confirmation. The sensitivity analysis omits these papers in full. The supplied scripts reproduce the calculations from the recorded codes.

## Citation

Lê, N. L., Abel, M.-H., & Laforge, B. (2026). *A systematic survey of knowledge grounding in educational AI agents* [Review data and analysis code, version 1.0.1]. GitHub. [Version 1.0.1](https://github.com/lengocluyen/educational-ai-agents-survey/tree/v1.0.1)

Machine-readable citation metadata are available in [CITATION.cff](CITATION.cff).
