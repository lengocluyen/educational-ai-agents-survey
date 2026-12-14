# Coding guide

The 133 included papers carry identifiers S001–S133. Each paper contributes once to a paper-level count. Several papers may describe the same system or share a sample. The [paper list](../data/papers.csv) identifies four groups of related papers and specifies the cited version, publication year and checksum of each source PDF. Page numbers in the evidence records count from the first PDF page, including any cover page.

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

The field `human_learning` in `outcome_type` corresponds to `assessment_findings=yes`. It includes positive, mixed and null findings as well as assessments of assisted work. It should not be read as a count of learning benefits. The [teacher workflow file](../data/teacher_workflow.json) records six papers with quantitative indicators, three with qualitative accounts and one with insufficient measurement detail.

The [purpose file](../data/educational_purposes.json) defines seven groups and retains six uncertain assignments outside the positive counts. Each assignment uses the intended educational purpose, system action and relevant grounding. A study that uses simulated learners only to evaluate a tutor does not thereby assign a simulation role to that tutor.

## Assessment conditions and appraisals

The [appraisals](../data/assessment_appraisals.json) cover 29 papers. Of these, 23 reported assessment findings, three remained unclear and three had no qualifying result. The six domains cover comparison suitability, baseline differences, outcome validity, assessment independence, attrition and completeness of reporting.

The [assessment file](../data/assessment_conditions.json) contains 39 records in the 23 papers. Thirty-six have `result_reported=yes`. Each row represents an assessment family, condition or time point. Counts use distinct paper IDs per category. An assisted condition and an explicitly unaided condition in the same paper can each contribute to the relevant count.

| Field | Values |
| --- | --- |
| `ai_availability` | `assisted`, `explicit_unaided`, `not_reported`, `unclear` |
| `scoring_agent` | `human`, `automated`, `unspecified` |
| `timing_category` | `immediate_or_end_course`, `delayed`, `during_intervention`, `unclear` |

Human scoring does not establish unaided work. The transfer count requires a separately reported result for a new task. Describing a transfer task without its result is insufficient. None of the 23 papers provided a separate qualifying transfer result.

## Network and reproducibility

Each paper contributes once to each applicable purpose, grounding mechanism at level 4 or 5 and outcome type. Links count shared papers across different dimensions. The 89 nonzero links informed the VOSviewer layout. The figure displays 61 links shared by at least five papers. Colors distinguish the three dimensions. The [network files](../visualization) provide membership, coordinates and raw weights. The [counts script](../analysis/reproduce_counts.py) checks memberships and weights. Layout coordinates are supplied as recorded.

## Checking and interpretation

One researcher screened, extracted and coded the papers. Two researchers checked the decisions. Differences were discussed until agreement. There was no formal calibration exercise or independent agreement estimate. Google NotebookLM and OpenAI ChatGPT assisted with summaries. ChatGPT and Codex also supported extraction, coding, analysis scripts and synthesis. The authors checked the initial extraction and coding across all 133 papers.

The AI-assisted classifications of educational purposes, assessment conditions and teacher workflow have no separate author check recorded. Four assignments in `competency_outcome` await confirmation, in S014, S024, S032 and S054. The field `human_verification_status` distinguishes these records. The sensitivity calculation omits the four papers in full. Reproducing the arithmetic does not validate the underlying classification.
