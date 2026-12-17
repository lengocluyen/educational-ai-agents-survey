# Coding guide

The [survey dataset](../data/survey_coding.csv) includes one row per paper. Use `study_id` for joins, `citation` for the bibliography key and `source_url` and `source_location` to find the evidence. The cited year determines the year in Figure 2. A checksum identifies the source copy when available. Blank evidence fields indicate missing information. Related-paper notes identify known links. Absence of a note does not establish independent samples.

The [evidence file](../data/evidence.json) contains one entry per included paper. A field appears when the corresponding evidence was recorded. The [search account](search_strategy.md) explains how selected reports relate to the paper identifiers.

## Architecture and educational context

The survey codes dialogue, resource retrieval, structured domain knowledge, learner or task state, planning, tool use and multi-agent coordination. A paper can describe several features. For each feature, `yes` indicates a description, `no` an explicit absence, `not_documented` a missing description and `unclear` ambiguous evidence. Implementation status concerns the system as a whole. A proposal can include a detailed specification of a component.

Planning requires the system to select, construct or revise a sequence of actions. A fixed sequence of prompts alone does not qualify. Software used only to access a language model is outside the tool-use category. A task state may record progress or errors without estimating mastery. Where a state is described, `learner_state_origin` distinguishes real learners, simulated learners, both and uncertain cases. Intended audience and observed participants are separate attributes.

The [coordination table](../data/survey_architecture.csv) groups the 85 technical papers using several inputs by `multi_agent_coordination`. The columns count papers with a shared decision, a test of that decision, and a comparison varying an input at that decision. The `untraced` column counts papers where the evidence did not establish joint use. In the [network data](../visualization/age/age_outcomes.csv), coordination and use of a learner model co-occur in 46 papers. Of these, 37 report technical outcomes and 11 directly test the model. Six report learner assessment results. None of the six directly tests the learner model.

## Knowledge grounding

The five `level_` columns give the highest level supported for each grounding mechanism. The codes describe documentation and testing. A test with a null result can qualify for level 5.

| Level | Evidence required |
| --- | --- |
| 0 | The inspected sections do not document the mechanism. |
| 1 | The paper names the mechanism in connection with the system. |
| 2 | The information guides the design. |
| 3 | The paper specifies a representation, including a proposed module. |
| 4 | An implemented operation uses the information to retrieve a resource, make a judgment, choose a task or adapt support. |
| 5 | A test targets the mechanism or its representation, for example through a change to the component, a prediction, agreement with reference marks or a check of fidelity to a source. |
| U | The presence or level is uncertain. |

| Mechanism | Interpretation |
| --- | --- |
| `document_retrieval` | Selection of material from a source outside the model for a query or task. Graph lookup and selection of records from a portfolio can qualify under the survey rule. The focused check distinguishes teaching materials from personal records. Supplying the same complete document in a prompt alone does not. |
| `knowledge_graph` | Educational concepts and relations, including links between prerequisite skills. A similarity index alone does not establish a graph. |
| `ontology_semantic_web` | Formal categories, relations, constraints or semantic rules. An explicit schema can qualify at level 3. Level 4 requires an operation guided by its defined types or constraints. Graph edges alone are insufficient. |
| `learner_model` | An explicit representation of the learner, such as a mastery estimate, a misconception or a profile of characteristics used to personalize learning material. Conversation history alone does not qualify. |
| `competency_outcome` | Objectives, assessment criteria, rubrics or explicit competency representations. A rubric used solely by evaluators provides no evidence that the agent used it. |

Figure 8 starts from the 167 papers with technical outcomes. Of these, 150 used or directly tested a mechanism (level 4 or 5). In each bar, the dark segment counts direct tests of that mechanism (level 5) and the light segment counts use without a direct test of that mechanism (level 4).

The [analysis by mechanism](../analysis/derive.py) subdivides level 4 according to whether the authors tested another mechanism in the same system.
- **Only other types tested** means level 4 in the row and level 5 for at least one other mechanism.

For instance, S008 evaluated graph-based diagnosis using simulated profiles. Its graph code is 5 and its retrieval code is 4. It contributes to the dark segment for graphs and the light segment for retrieval.

Use `objective` for an educational goal, `criteria` for assessment criteria or a rubric and `competency` for an explicit representation of skills or mastery targets. The most specific representation determines `criterion_type`.

## Evaluation and educational purposes

Each of the 258 papers has one primary design. Human evaluations may be randomized, nonrandomized comparative, uncontrolled pre/post or observational. Other categories are technical benchmark, conceptual design or demonstration, and unclear design. Expert ratings of system outputs alone count as technical evaluation.

The five outcome categories overlap. Technical outputs include quality checks on retrieval, generated content and grading. Assisted performance covers tasks completed with help. Knowledge or skill assessment findings require an identifiable assessment and a reported result. A perception survey measures acceptance or usability. Teacher workflow covers time, judgment, delegation or instructional action. Safety, privacy, fairness and cognitive load are interpreted in the relevant settings. A paper can have more than one outcome and may have no completed evaluation.

In the coding table, `human_learning` in `outcomes` corresponds to `assessment_finding=yes`. It includes positive, mixed and null findings as well as assessments of assisted work. The workflow field in the evidence file describes measures of time, judgement and instructional action. The [purpose definitions](../data/purpose_rules.json) explain all seven groups. A vertical bar separates multiple purposes or outcomes.

## Assessment conditions and appraisals

The [assessment file](../data/survey_assessments.csv) distinguishes outcomes, conditions and time points. Count each paper once within a category when `result_reported=yes`. A paper can contribute to several categories. Of 68 appraised papers, 62 reported an identifiable result, three were unclear and three lacked a qualifying result. The learner_contrast entry records the comparison or the reason why no eligible contrast was identified for each of the 62 papers. Appraisals cover comparator suitability, baseline differences, outcome validity, assessment independence, attrition and completeness of reporting.

| Field | Values |
| --- | --- |
| `ai_availability` | `assisted`, `explicit_unaided`, `not_reported`, `unclear` |
| `scoring_agent` | `human`, `automated`, `unspecified` |
| `timing_category` | `immediate_or_end_course`, `delayed`, `during_intervention`, `unclear` |

Human scoring alone does not establish unaided work. A delayed assessment requires a separate follow-up result. Six records in five papers meet this criterion. R00580 contributes two follow-ups. A repeated test can measure later performance without establishing transfer to another task.

Transfer requires a separate result on a new task. No such result was identified in 29 papers. For the other 33, the evidence was unclear. Both categories remain distinct.

The `learner_comparison` codes describe comparisons reporting a learner result. A narrow comparison varies one documented operation or setting. A module comparison changes how an input is constructed or used while retaining the same instructional function. The component count includes both. A policy comparison varies access to, or the timing of, grounded support in the same interactive environment and task. Replacing the adviser or changing who delivers instruction does not qualify. The broader policy count includes component comparisons. The code `none` indicates that no qualifying comparison was identified.

## Mechanism tests

The [test table](../data/survey_tests.csv) covers each active mechanism in each technical paper. A level 4 mechanism receives the code `none`. For level 5, use the first applicable test type in the table.

| Type | Decision rule | Example |
|---|---|---|
| comparison | Compare configurations of a named component within a common task and system. Record the operations that change and the information available about the alternative. | In S135, adding graph access varies the graph channel. Both configurations use vector retrieval. |
| fidelity | Check the use of retrieved material in the response. | S145 compares the answer to retrieved passages. |
| output | Measure a specific output, including the selected material or a score assigned under a rubric. | S117 describes topic coverage in selected exercises. |
| representation | Test a representation or estimate against data or references. | S147 assesses extracted entities and relations. |
| none | The operation is described, but no qualifying test is reported. | S148 tests whether to answer or refer a question. It provides no passage measure. |

A comparison of two complete systems cannot identify the contribution of a component. A technical score for an answer, latency alone, a proposed metric or an illustrative screenshot does not establish a test of passage selection. A simulation qualifies for the process it measures. For a technical paper with multiple mechanisms compare the number at level 5 to the number at levels 4 or 5. Zero tests, a strict subset and equality give the categories none, some and all.

The [coverage table](../data/survey_coverage.csv) compares 85 technical papers with several active mechanisms. Direct tests covered none, some and all mechanisms in 29, 49 and seven papers respectively. Requiring component comparisons gives 62, 21 and two. Requiring [separate variation](../data/independent_variation.csv) of each mechanism gives 66, 19 and zero. These counts concern any eligible task in the paper. For coverage at the selected decision, use only common_decision=yes and examine tested_at_decision and component_at_decision.

## Decisions and sensitivity analyses

The [decision rules](action_rules.md) specify how to trace inputs across agents. `R`, `G`, `O`, `L` and `C` represent resource retrieval, knowledge graphs, ontologies, learner models and educational objectives or criteria. In the paper table, `active` lists mechanisms at levels 4 or 5 and `tested` lists those at level 5. A dash indicates an empty set. `common=yes` identifies a decision using all active inputs in a technical paper with multiple mechanisms. `action_tests` lists the inputs tested at that decision and `action_comparisons` the inputs varied in a component comparison. A negative common-decision flag includes papers outside this analysis.

The main population consists of all rows. For the first sensitivity analysis, omit records with `omit_targeted=yes` to examine the influence of targeted searches and title checks. For the second, omit records with `omit_two_groups=yes` to examine the influence of the bibliographic and adaptive support checks. Apply each filter separately. The [sample counts](../data/survey_counts.csv) and [input results](../data/survey_inputs.csv) give the denominators.

## Source checking

One researcher screened, extracted and coded the initial records. Two others checked the decisions. The researchers resolved differences by discussion without a formal calibration exercise. Google NotebookLM and OpenAI ChatGPT assisted with summaries. ChatGPT and Codex also helped with screening, extraction, coding, analysis and writing. Reviewers used ten forms with visible suggestions. The checks overlapped and did not provide an independent agreement estimate.

| Check | Evidence examined |
| --- | --- |
| 1 | Technical outcomes and five grounding levels. Reviewers corrected four levels. |
| 2 | Purpose, educational criteria, assessment conditions, appraisals and teacher workflow. |
| 3 | Eligibility, source access, version links, learner comparisons and selected codes for a programming tutor. |
| 4 | Eleven judgments on portfolio assessment and MetaTutor. |
| 5 | Mechanism links, configuration changes, assessments, eligibility and instructional comparisons. |
| 6 | Task-level evidence in 40 papers. Two produced a learner estimate as an output. The matched input analysis covers the other 38. |
| 7 | Educational actions, inputs and measures in 26 full texts. |
| 8 | Eligibility decisions and checks of selected inputs, actions and tests in 41 papers. |
| 9 | Paper-level classifications, including 53 assessment records from 30 papers. Six evidence notes required clarification. |
| 10 | An author examined all 11 proposed inclusions from the title screen, accepted ten with their suggested codes, and excluded R01216. |

The source_check flag in decision records refers to checks 7 and 8 only. These cover 30 of the 53 common decisions, including 14 of the 16 with a linked test and four of the five component comparisons. Check 10 concerns the 11 proposed inclusions among [47 priority B records](focused_screening.csv). The other 36 decisions in that screen were AI-assisted. The separate_code_check field marks R00376, R00418 and R00987, whose codes the author confirmed after the worksheet. R00566 was included after a full-text decision and confirmation of its codes. The initial_code_review column preserves the initial worksheet entry and code_review records the final decision.

The 16 targeted abstract checks, the 110 checks of missing screening reasons and the separate-variation classifications used AI assistance. The field source_check has the narrower scope described above. An author checked the pharmacy simulation (R00053) and the campus information service (R00175) against the full papers and accepted both sets of codes. The 13 papers included from the [110-record check](screening.csv) received AI-assisted full-text classifications without a separate author check. They are R00237, R00344, R00366, R00427, R00465, R00484, R00594, R00747, R00754, R00846, R00853, R00862, R00995. The field `verification_status` identifies them in the data. Excluding them gives 16 of 50 decisions tested and five component comparisons, compared with 16 of 53 and five in the full survey.
