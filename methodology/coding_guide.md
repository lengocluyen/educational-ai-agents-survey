# Coding guide

The 166 included papers carry identifiers S001–S166. Each paper contributes once to a paper-level count. Several papers may describe the same system or share a sample. The [paper list](../data/papers.csv) identifies six groups of related papers and specifies the cited version, publication year and 164 source PDF checksums. S149 uses full-text HTML and S166 was read without a local PDF checksum. Page numbers in the evidence records count from the first PDF page, including any cover page.

Join the datasets by `study_id`. The [selection records](selection_records.csv) call this identifier `report_id`. The [search documentation](search_strategy.md) explains the disposition of papers outside the included set. The publication year in a selection record can differ from the year of the cited version. Publication status reflects the version examined in the review.

## Architecture and educational context

The [architecture records](../data/architecture_context.json) describe dialogue, resource retrieval, structured domain knowledge, learner or task state, planning, tool use and multi-agent coordination. A paper can describe several features. For each feature, `yes` indicates a description, `no` an explicit absence, `not_documented` a missing description and `unclear` ambiguous evidence. Implementation status concerns the system as a whole. A proposal can include a detailed specification of a component.

Planning requires the system to select, construct or revise a sequence of actions. A fixed sequence of prompts alone does not qualify. Software used only to access a language model is outside the tool-use category. A task state may record progress or errors without estimating mastery. The learner-state source distinguishes real learners, simulated learners, both and uncertain cases. Intended audience and observed participants are separate attributes.

## Knowledge grounding

The [extraction records](../data/review_extraction.json) assign each mechanism the highest level supported by the evidence in the paper. These codes describe documentation and testing. A null result can meet the criteria for level 5.

| Level | Evidence required |
| --- | --- |
| 0 | The inspected sections do not document the mechanism. |
| 1 | The paper names the mechanism in connection with the system. |
| 2 | The information guides the design. |
| 3 | The paper specifies a representation, including a proposed module. |
| 4 | An implemented operation uses the information to retrieve a resource, make a judgment, choose a task or adapt support. |
| 5 | A test targets the mechanism or its representation, for example through a change to the component, a prediction, agreement with reference marks or a check of fidelity to a source. |
| U | The presence or level is uncertain. This is stored as JSON `null`. |

| Field under `grounding_levels` | Interpretation |
| --- | --- |
| `document_retrieval` | Selection of external educational material in response to a query or task. Graph lookup can qualify. Supplying the same complete document in a prompt alone does not. |
| `knowledge_graph` | Educational concepts and relations, including links between prerequisite skills. A similarity index alone does not establish a graph. |
| `ontology_semantic_web` | Formal categories, relations, constraints or semantic rules. |
| `learner_model` | An explicit representation of the learner, such as a mastery estimate or a misconception. Conversation history alone does not qualify. |
| `competency_outcome` | Objectives, assessment criteria, rubrics or explicit competency representations. A rubric used solely by evaluators provides no evidence that the agent used it. |

For a given mechanism, the direct-evaluation comparison starts with papers reporting a technical outcome and level 4 or 5 for that mechanism. The [analysis](../analysis/derive.py) places each eligible paper in one column per row.

- **This type tested** means level 5 for the mechanism in that row. Other tests may also be present.
- **Only other types tested** means level 4 in the row and level 5 for at least one other mechanism.
- **No type tested directly** means level 4 in the row and no documented level 5 in that paper.

For example, S008 evaluated graph-based diagnosis using simulated profiles. Its graph code is 5 and its retrieval code is 4. It therefore contributes to the first column for the graph and the second for retrieval. The evidence supports a comparison in simulation. The design leaves effects on actual learners open.

## Evaluation and educational purposes

Each paper has one primary design. Human evaluations may be randomized, nonrandomized comparative, uncontrolled pre/post or observational. Other categories are technical benchmark, conceptual design or demonstration, and unclear design. Expert ratings of system outputs alone count as technical evaluation.

The five outcome categories overlap. Technical outputs include quality checks on retrieval, generated content and grading. Assisted performance covers tasks completed with help. Knowledge or skill assessment findings require an identifiable assessment and a reported result. A perception survey measures acceptance or usability. Teacher workflow covers time, judgment, delegation or instructional action. Safety, privacy, fairness and cognitive load are interpreted in the relevant settings. A paper can have more than one outcome and may have no completed evaluation.

The field `human_learning` in `outcome_type` corresponds to `assessment_findings=yes`. It includes positive, mixed and null findings as well as assessments of assisted work. It should not be read as a count of learning benefits. The [teacher workflow file](../data/teacher_workflow.json) records seven papers with quantitative indicators, four with qualitative accounts and one with insufficient measurement detail.

The [purpose file](../data/educational_purposes.json) defines seven groups and retains two uncertain assignments outside the positive counts. Each assignment uses the intended educational purpose, system action and relevant grounding. A study that uses simulated learners only to evaluate a tutor does not thereby assign a simulation role to that tutor.

## Assessment conditions and appraisals

The [appraisals](../data/assessment_appraisals.json) cover 32 papers. Of these, 26 reported assessment findings, three remained unclear and three had no qualifying result. The six domains cover comparison suitability, baseline differences, outcome validity, assessment independence, attrition and completeness of reporting.

The [assessment file](../data/assessment_conditions.json) contains 45 records in the 26 papers. Forty-two have `result_reported=yes`. Each row represents an assessment family, condition or time point. Counts use distinct paper IDs per category. An assisted condition and an explicitly unaided condition in the same paper can each contribute to the relevant count.

| Field | Values |
| --- | --- |
| `ai_availability` | `assisted`, `explicit_unaided`, `not_reported`, `unclear` |
| `scoring_agent` | `human`, `automated`, `unspecified` |
| `timing_category` | `immediate_or_end_course`, `delayed`, `during_intervention`, `unclear` |

Human scoring does not establish unaided work. The transfer count requires a separately reported result for a new task. Describing a transfer task without its result is insufficient. None of the 26 papers provided a separate qualifying transfer result.

## Mechanism tests

The [mechanism file](../data/mechanism_audit.csv) lists 183 operational or tested pairs in papers reporting technical outcomes, plus a separate decision for S097 outside this analysis. Join on paper identifier and mechanism. Level 4 has test type none. At level 5 one test is counted per pair. Where more than one test applies, the first applicable category below determines the count. The evidence field may mention additional tests.

| Type | Decision rule | Example |
|---|---|---|
| comparison | Change the mechanism with the other main components fixed. Inspect the actual conditions, including any bundled changes. | In S135, adding graph access varies the graph channel. Both configurations use vector retrieval. |
| fidelity | Check the use of retrieved material in the response. | S145 compares the answer to retrieved passages. |
| output | Measure a specific output, including the selected material or a score assigned under a rubric. | S117 describes topic coverage in selected exercises. |
| representation | Test a representation or estimate against data or references. | S147 assesses extracted entities and relations. |
| none | The operation is described, but no qualifying test is reported. | S148 tests whether to answer or refer a question. It provides no passage measure. |

An uncontrolled bundled change provides no isolated component comparison. A technical score for an answer, latency alone, a proposed metric or an illustrative screenshot does not establish a test of passage selection. A simulation qualifies for the process it measures. For a technical paper with multiple mechanisms compare the number at level 5 to the number at levels 4 or 5. Zero tests, a strict subset and equality give the categories none, some and all.

The [secondary evidence file](../data/secondary_audit.csv) records the most specific educational information described. Assign competency for a representation of knowledge components, skills or mastery targets, criteria for a rubric, a score rule or assessment criteria, and objective for a stated goal or educational task. This priority is independent of evidence level. Use undocumented when the paper gives no qualifying information and unclear when classification is ambiguous. The purpose_added field identifies additions from the purpose check of the original set. For complete assignments use educational_purposes.json. For new papers, follow the cited source sections and the dedicated assessment and workflow records.

## Source versions and checking

The [version inventory](versions.csv) contains the 34 records initially flagged as preprints. Searches by title in Crossref and OpenAlex on 15 December 2026 examined up to six and eight leading candidates respectively, with checks of candidate DOIs, titles and authors. The PDF of S118 is the journal article. For the other 33 the analysis retains the examined preprint. Six publications have strong or explicit links, eight are possible matches and 19 have no clear match in this check. A metadata link alone does not establish identical content. For example, the comparator for S064 warrants comparison across versions. Selection records retain identifiers used in discovery. See papers.csv for the version cited. The field publication_status_independently_updated records a change in bibliographic status. It does not record author validation or peer review.

For S001–S133 one researcher screened and coded, two checked and differences were resolved by discussion. There was no formal calibration or measured independent agreement. The authors confirmed checks of the initial extraction. The review_extraction.json status applies to those initial records and any pending updates. For 18 original papers a mechanism level changed in the source audit. Four others (S014, S024, S032 and S054) already had pending grounding decisions. All 22 carry prior_author_check_confirmed_grounding_update_pending. Other original records retain author_check_confirmed for the initial extraction only. The 33 additional papers have new_ai_extraction_pending_author_check.

Google NotebookLM and OpenAI ChatGPT assisted with summaries. ChatGPT and Codex also assisted with screening, coding, data extraction, scripting and synthesis. Supplementary selection, additional papers, mechanism tests and secondary classifications (purpose, objective type, assessment conditions and workflow) await separate author review. The analysis scripts validate consistency and arithmetic. They cannot verify a reading of a source.

## Reproduction

The [analysis instructions](../analysis/README.md) describe all samples and the fixed layout of the optional network files. Network weights are counts of shared papers. A co-occurrence does not establish that the evaluation tested a mechanism.
