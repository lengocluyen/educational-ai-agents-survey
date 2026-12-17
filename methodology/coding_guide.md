# Coding guide

The [survey coding table](../data/survey_coding.csv) contains one row for each of the 233 eligible papers. Its `study_id` corresponds to `record` in the [decision data](../data/expanded_papers.csv). All 233 papers have architecture, educational purpose, design, grounding and evaluation codes. A paper contributes once to each applicable paper-level count.

The S identifiers refer to 168 papers coded together (S001 to S164 and S166 to S169). The 65 R identifiers come from the [screening records](reassessment.md). Both sets are included in the survey and both VOSviewer maps. S165 remains in the selection history as an exclusion.

Use `report` in the [Figure 1 table](../data/selection_flow.csv) for the original collection and `report_id` in the [earlier selection file](selection_records.csv). The [search account](search_strategy.md) explains the sources. The [paper list](../data/papers.csv) identifies seven families of related papers among the S records and gives 164 PDF checksums. S149, S168 and S169 use publisher HTML and S166 has no local PDF checksum. The [author coding file](../data/author_coding_65.json) gives article links for all R records and file checksums for 58. Page numbers start at the first page of the PDF. HTML references use sections or tables.

## Scope of coding

The [action rules](action_rules.md) explain how to trace information to an educational decision. The [field definitions](reassessment.md) distinguish tests anywhere in a paper, tests at that decision and comparisons with learner scores. The [assessment table](../data/survey_assessments.csv) gives individual measurement conditions. The [technical table](../data/survey_tests.csv) links active inputs to tests. The sections on individual forms describe the scope of each of the nine assisted checks.

## Architecture and educational context

The [earlier architecture records](../data/architecture_context.json) and the [ninth form](../data/author_coding_65.json) describe dialogue, resource retrieval, structured domain knowledge, learner or task state, planning, tool use and multi-agent coordination. A paper can describe several features. For each feature, `yes` indicates a description, `no` an explicit absence, `not_documented` a missing description and `unclear` ambiguous evidence. Implementation status concerns the system as a whole. A proposal can include a detailed specification of a component.

Planning requires the system to select, construct or revise a sequence of actions. A fixed sequence of prompts alone does not qualify. Software used only to access a language model is outside the tool-use category. A task state may record progress or errors without estimating mastery. Where a state is described, `learner_state_origin` distinguishes real learners, simulated learners, both and uncertain cases. Intended audience and observed participants are separate attributes.

The [coordination table](../data/survey_architecture.csv) groups the 74 technical papers using several inputs by `multi_agent_coordination`. The columns count papers with a shared decision, a test of that decision, and a comparison varying an input at that decision. The `untraced` column counts papers where the evidence did not establish joint use. In the [network data](../visualization/age/age_outcomes.csv), coordination and use of a learner model co-occur in 45 papers. Of these, 36 report technical outcomes and 11 directly test the model. Six report learner assessment results. None of the six directly tests the learner model.

## Knowledge grounding

For each paper we assigned the highest level supported for each grounding mechanism. The [earlier extractions](../data/review_extraction.json) and [ninth form](../data/author_coding_65.json) use `grounding_levels`. The survey table has one `level_` column per mechanism. These levels describe documentation and testing. A test with a null result can qualify for level 5.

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
| `document_retrieval` | Selection of material from a source outside the model for a query or task. Graph lookup and selection of records from a portfolio can qualify under the survey rule. The focused check distinguishes teaching materials from personal records. Supplying the same complete document in a prompt alone does not. |
| `knowledge_graph` | Educational concepts and relations, including links between prerequisite skills. A similarity index alone does not establish a graph. |
| `ontology_semantic_web` | Formal categories, relations, constraints or semantic rules. An explicit schema can qualify at level 3. Level 4 requires an operation guided by its defined types or constraints. Graph edges alone are insufficient. |
| `learner_model` | An explicit representation of the learner, such as a mastery estimate or a misconception. Conversation history alone does not qualify. |
| `competency_outcome` | Objectives, assessment criteria, rubrics or explicit competency representations. A rubric used solely by evaluators provides no evidence that the agent used it. |

Figure 8 starts from the 150 papers with technical outcomes. Of these, 134 have at least one active category (level 4 or 5). For each category, [derive.py](../analysis/derive.py) places a paper in one column according to the test evidence.

- **This type tested** means level 5 for the mechanism in that row. Other tests may also be present.
- **Only other types tested** means level 4 in the row and level 5 for at least one other mechanism.
- **No type tested directly** means level 4 in the row and no documented level 5 in that paper.

For example, S008 evaluated graph-based diagnosis using simulated profiles. Its graph code is 5 and its retrieval code is 4. It therefore contributes to the first column for the graph and the second for retrieval. The evidence supports a comparison in simulation. The design leaves effects on actual learners open.

## Evaluation and educational purposes

Each of the 233 papers has one primary design. Human evaluations may be randomized, nonrandomized comparative, uncontrolled pre/post or observational. Other categories are technical benchmark, conceptual design or demonstration, and unclear design. Expert ratings of system outputs alone count as technical evaluation.

The five outcome categories overlap. Technical outputs include quality checks on retrieval, generated content and grading. Assisted performance covers tasks completed with help. Knowledge or skill assessment findings require an identifiable assessment and a reported result. A perception survey measures acceptance or usability. Teacher workflow covers time, judgment, delegation or instructional action. Safety, privacy, fairness and cognitive load are interpreted in the relevant settings. A paper can have more than one outcome and may have no completed evaluation.

In the coding table, `human_learning` in `outcomes` corresponds to `assessment_finding=yes`. It includes positive, mixed and null findings as well as assessments of assisted work. The [earlier workflow records](../data/teacher_workflow.json) and [ninth form](../data/author_coding_65.json) identify 15 papers with teacher workflow outcomes. Nine give quantitative indicators, five provide qualitative accounts and one gives insufficient measurement detail.

The [earlier purpose file](../data/educational_purposes.json) defines seven groups and retains two uncertain assignments outside the positive counts. The `purpose_groups` column applies the same rules across both sets of papers. Each assignment uses the intended educational purpose, system action and relevant grounding. A study that uses simulated learners only to evaluate a tutor does not thereby assign a simulation role to that tutor.

## Assessment conditions and appraisals

We selected papers for detailed appraisal when an account of teaching or practice identified a possible assessment, measure of achievement or learning result. A qualifying result requires a specified assessment or measure and an observed result for learners during or after instruction. In S018, residents solved cases solely as a reference benchmark for AI. In S160, students made diagnostic decisions during instruction. The latter counts as assisted assessment. Practice logs without a distinct assessment, as in S167, do not qualify. The [earlier comparison file](../data/assessment_comparisons.csv) gives the comparison designs for the 27 S papers with qualifying results. The `learner_comparison` column of the survey table covers both sets of papers. In S053 the advice changed in selection, generation and timing. S144 varied graph expansion in retrieval and measured an immediate test score. The extra context also varied.

We appraised 63 papers across six domains covering comparator suitability, baseline differences, outcome validity, assessment independence, attrition and completeness of reporting. The [earlier appraisals](../data/assessment_appraisals.json) include 27 papers with results, three with unclear findings and three without a qualifying result. The [ninth form](../data/author_coding_65.json) supplies appraisals for 30 further papers with results.

The [assessment table](../data/survey_assessments.csv) contains 99 records, 46 from the [earlier assessment file](../data/assessment_conditions.json) and 53 from the ninth form. Each row represents a measure, condition or time point. Filter on `result_reported=yes` to obtain 96 records in 57 papers. Count each paper once within each category. A paper may contribute to several categories, for example when it tests assisted and unaided work.

| Field | Values |
| --- | --- |
| `ai_availability` | `assisted`, `explicit_unaided`, `not_reported`, `unclear` |
| `scoring_agent` | `human`, `automated`, `unspecified` |
| `timing_category` | `immediate_or_end_course`, `delayed`, `during_intervention`, `unclear` |

Human scoring alone does not establish unaided work. A delayed assessment requires a separate follow-up result. Six records in five papers meet this criterion. R00580 contributes two follow-ups. A repeated test can measure later performance without establishing transfer to another task.

Transfer requires a separate result on a new task. Among the 27 S papers with assessment results, the earlier coding did not identify a qualifying transfer result. For the other 30 papers, the ninth form records `transfer_result_reported=unclear` for all 53 measures. The exported decisions contain no separate field for administration of a transfer task. The combined table marks this field unclear for these measures.

## Mechanism tests

The [test table](../data/survey_tests.csv) has 264 active paper and mechanism pairs from the 134 technical papers with an active category. The [earlier mechanism file](../data/mechanism_audit.csv) contributes 194 pairs. Its separate entry for S097 falls outside the technical sample. The [ninth form](../data/author_coding_65.json) contributes 70 pairs. Join on `study_id` and `mechanism`. Level 4 has test type `none`. For level 5, use the first applicable test type in the order below. Additional measures may appear in the evidence notes.

| Type | Decision rule | Example |
|---|---|---|
| comparison | Compare configurations of a named component within a common task and system. Record the operations that change and the information available about the alternative. | In S135, adding graph access varies the graph channel. Both configurations use vector retrieval. |
| fidelity | Check the use of retrieved material in the response. | S145 compares the answer to retrieved passages. |
| output | Measure a specific output, including the selected material or a score assigned under a rubric. | S117 describes topic coverage in selected exercises. |
| representation | Test a representation or estimate against data or references. | S147 assesses extracted entities and relations. |
| none | The operation is described, but no qualifying test is reported. | S148 tests whether to answer or refer a question. It provides no passage measure. |

A comparison of two complete systems cannot identify the contribution of a component. A technical score for an answer, latency alone, a proposed metric or an illustrative screenshot does not establish a test of passage selection. A simulation qualifies for the process it measures. For a technical paper with multiple mechanisms compare the number at level 5 to the number at levels 4 or 5. Zero tests, a strict subset and equality give the categories none, some and all.

The [coverage table](../data/survey_coverage.csv) compares evidence requirements across the 74 technical papers with multiple active categories. Under the primary rule, 25 tested none, 43 tested some and six tested all. Requiring a component comparison leaves 56, 16 and two respectively. This count concerns any eligible task in the paper. The columns `tested_at_decision` and `component_at_decision` in the test table additionally require a link to the selected decision. Restrict the denominator to `common_decision=yes` for that analysis.

The two selection checks for Figure 9 use the [sample counts](../data/expanded_counts.csv). Omitting the targeted routes leaves 62 technical papers with multiple active categories among 209 papers. Omitting the 29 papers assessed for eligibility on form 8 leaves 64 among 204. Both checks start from 233.

The [secondary evidence file](../data/secondary_audit.csv) and ninth form record the most specific educational information described. Use `competency` for a representation of knowledge components, skills or mastery targets, `criteria` for a rubric, a score rule or assessment criteria, and `objective` for a stated goal or educational task. This priority is independent of evidence level. Use `undocumented` when the paper gives no qualifying information and `unclear` for ambiguous cases. The earlier `purpose_added` field identifies changes in the first set of purpose assignments. For all assignments use the [survey coding table](../data/survey_coding.csv).

## Source versions and checking

For the 168 papers with S identifiers, the [source inventory](source_versions.csv) records the first copy and checksum, the citation, the version used in analysis and the basis for the eligibility date. Seven initial copies have no definite source date. An eligibility date may describe publication, deposit or other evidence of availability, with its precision retained. See [search documentation](search_strategy.md) for the four date proxies. For S117 use the published Table 2 for calibration. The paper list holds the checksum of the copy used for analysis. The 18 additional arXiv or medRxiv copies are flagged by their initial source, even when the analysis later used a published copy. S167 was obtained as a published journal article from a repository after that inventory. Its DOI and journal pagination appear on the article.

For the 18 copies and S144, six checks used relevant results in published full text, one used an excerpt and 12 used abstracts. Five of the six full-text checks agreed on the results compared. For S117 only the publication reported the calibration values. The indexed proceedings abstract for S144 supports the sample size. The group means and conditions come from arXiv v7.

The [version inventory](versions.csv) contains the 34 S records initially flagged as preprints. Searches by title in Crossref and OpenAlex on 15 December 2026 examined up to six and eight leading candidates respectively, with checks of candidate DOIs, titles and authors. The PDF of S118 is the journal article. For the other 33 the analysis retains the examined preprint. Six publications have strong or explicit links, eight are possible matches and 19 have no clear match in this check. A metadata link alone does not establish identical content. For example, the comparator for S064 warrants comparison across versions. Selection records retain identifiers used in discovery. See papers.csv for the version cited. The field publication_status_independently_updated records a change in bibliographic status. It does not record author validation or peer review.

For S001–S133 one researcher screened and coded, two checked and differences were resolved by discussion. There was no formal calibration or measured independent agreement. The field baseline_extraction_status preserves the status at the time of the initial audit. That audit changed 22 levels across 18 papers. Four additional papers (S014, S024, S032 and S054) had interpretation queries. Those 22 papers define a fixed sensitivity subset.

Google NotebookLM and OpenAI ChatGPT assisted with summaries. ChatGPT and Codex also assisted with screening, coding, data extraction, scripting and synthesis. In the first exercise a reviewer checked six items against the original source for each paper from S001 to S166. These items cover the presence of technical outputs and the five grounding levels, including the test type where applicable. The reviewer retained 992 of 996 suggestions. The field human_verification_status records the scope of checking. The first two forms included S165, which the authors subsequently excluded. These assisted judgments provide no independent agreement estimate.

The [four changes](../data/assisted_coding_changes.csv) give the proposed levels, selected levels and supporting locations. The old_level column in mechanism_audit.csv refers only to the initial audit of S001–S133. In S154 the reviewed level for the learner model is 3. Separately, a consistency check marked the broader learner-state field as present with unclear origin because the planner specifies a perceived level as an input (PDF pp. 4–5, 7). This related edit falls outside the six reviewer decisions.

### Educational classifications

In the [second assisted review](assisted_review_coverage.csv), a reviewer checked 255 records against the original papers and accepted all proposed classifications. Each decision covered the fields shown together in one record. The form displayed suggested answers, explanations, source locations and excerpts. The totals count records and do not provide an estimate of agreement between independent reviewers.

| Record | Records | Papers | Fields checked together |
| --- | ---: | ---: | --- |
| Purpose and objective type | 166 | 166 | Educational purposes, uncertain additional purposes and the most specific type of objective, criterion or competency |
| Assessment conditions | 45 | 26 | Result availability, AI access, scoring, timing, administration of a transfer task and reporting of a transfer result |
| Appraisal | 32 | 32 | Whether a knowledge or skill result was identifiable and the six appraisal domains |
| Teacher workflow | 12 | 12 | Activity, form of evidence, measure, finding and measurement limitation |

Papers can contribute to several rows. Three assessment records lacked a clear separate result and remain outside the reported-result counts. Accepting an uncertain classification preserves that uncertainty, including the additional purposes in S089 and S095. The workflow check covered the 12 detailed records. The form allowed the reviewer to flag missing records.

The field `audit_scope` in the secondary evidence file describes the original extraction and the check of purpose and objective type. The appraisal records use `appraisal_review_status` for the finding status and six domains. The first exercise confirmed the grounding levels in S014, S024, S032 and S054. The corresponding evidence notes now reflect those decisions. The historical `baseline_extraction_status` values remain in place to define the original sensitivity groups.

### Review of selection, coding and learner comparisons

The [185 worksheet decisions](author_review.csv) preserve the original proposals, visible suggestions, reviewer answers and final dispositions. The reviewer selected every suggestion. Two suggestions called for further review. The authors resolved both by exclusion. The review used visible answers throughout, so acceptance rates measure the use of suggestions.

- Of the 145 selection items, 95 concern follow-up dispositions in the selection inventory. The other 50 cover S111, 39 preliminary exclusions and ten linked records. The reviewer recorded 125 original-source checks and 60 publication or abstract checks across all 185 items. The authors clarified that the reviewer obtained the sources separately for 30 of the 125 and also read the full article for NR033. The recorded basis is preserved alongside these clarifications. An original source can be a record for a dataset or other non-article item.
- The 14 coding decisions cover S018 and S160 assessment status, two decisions on S050, one on S117 and nine on S167. The [changes](../data/post_review_changes.csv) retain the earlier values. In S050 the risk identification rate tests a learner estimate and provides a technical outcome. In S117 the calibration result tests the model against simulated responses. Both learner models were classified at level 5.
- The reviewer checked the 26 learner comparisons available at the time of review. The [comparison file](../data/assessment_comparisons.csv) includes one further assessment paper, S169.

### Full-text coding of two recovered papers

The third form covered the eligibility of S168 and S169. We used AI assistance to extract and code the two papers. On the [fourth form](two_paper_review.csv), a reviewer recorded a full-text check for each item and accepted all 11 suggestions. Each row represents one decision and can cover several fields. The section numbers indicate where the form directed the reviewer.

- **Portfolio assessment (S168, NR027).** Five items covered design and purpose, retrieval and structured knowledge, the learner model, educational objectives and outcomes. The technical test compared estimates of learning difficulties. The 35 observations were instances of difficulty. The number of students was unspecified.
- **MetaTutor (S169, NR033).** Six items covered design and purpose, grounding, assessment conditions, the learner comparison, the appraisal and possible sample overlap. One decision covered all six appraisal domains. The study compared normalized knowledge gains with and without prompts and feedback. The gain calculation used the pretest score. The paper did not specify the scorer or whether students could use AI during the posttest.

S061 and S169 share a system, research team and similar study procedures. The extent of participant overlap remains unknown. The related-paper sensitivity analysis retains only S061 from this pair.

## Reproduction

The [analysis instructions](../analysis/README.md) describe all samples and the fixed layout of the optional network files. Network weights are counts of shared papers. A co-occurrence does not establish that the evaluation tested a mechanism.

## Earlier task and component records for the 168 S papers

The following two sections document the task-level extraction used for the focused checks. For the analysis of all 233 papers use the [decision rules](action_rules.md) and [survey table](../data/survey_coding.csv).

The [decision links](../data/decision_links.csv) cover 54 S papers with a technical outcome and two or more active categories (levels 4 or 5). A link requires evidence that a specific action uses information directly or through an intermediate result, or produces the learner estimate under study. A common database or inclusion in the same paper is insufficient. The field active_mechanisms lists the categories. The field linked_mechanisms preserves the set linked to the focal action on the fifth form. Its empty value denotes separate actions or unclear evidence.

- all_linked means that every active category was linked to the same action. The direction of each link is recorded separately.
- subset_linked means that at least two active categories informed the action and another category did not have a documented link.
- separate means that the paper described different actions without a shared use of two categories.
- unclear means that the evidence did not establish how the inputs were used.

The columns educational_context, evidence_in_paper and outcome_locations come from the extraction records. The column direct_tests_in_paper gives the category and type of each direct test in the [mechanism records](../data/mechanism_audit.csv). These tests can occur elsewhere in the paper. Coverage of the categories does not by itself establish the quality of the common action.

The [component records](../data/component_contrasts.csv) distinguish one operation or setting under a common protocol (narrow_change), several changes within a module (module_change) and insufficient information about the alternative (unclear). The [learner comparison file](../data/assessment_comparisons.csv) records a component comparison only when the learner result belongs to that experiment. The contrast_type field describes that change. S144 added graph expansion within the same retrieval tutor. The paper gives no measured amount of text per condition. In S053 the advisor, message generation and timing changed together. Neither condition held the advisor constant while varying its use of player state.

The [assessment boundaries](../data/outcome_boundaries.csv) give the reasons for counting assisted diagnostic decisions and treating two other measures as evidence about practice. In S077 and S134, the comparisons reporting human results differ from the component comparisons in the technical tests. These decisions are preserved for the earlier sensitivity checks.

## Earlier task-level evidence for the 168 S papers

The [action records](../data/action_tests.csv) describe the evidence supporting each level 5 code. Identify a record by the paper, mechanism, tested task and endpoint. The 69 rows describe 64 distinct pairs in 59 papers. Several measures may share a record if the task, category, evidence type and relation are the same. A single measure can also inform two categories. This file covers the tests supporting the survey codes. Other experiments in the articles can address different questions.

The [action roles](../data/action_roles.csv) distinguish information available at the time of a decision from a learner estimate that the decision produces. The actor is described by function. Each active category appears once per paper, as input or output only. A previous estimate used in an update qualifies as an input even when the update produces another estimate (S055, p. 15). Raw observations alone do not count as a prior learner model. S089 applies rules to a script and S168 retrieves event records. Both produce estimates, so they remain in the common-action analysis and are omitted from the input-only analysis. This distinction concerns direction of use and leaves the five original verification files unchanged.

Within the task under study, identify the first agent choice or output that uses the linked information together. Use the action recorded in decision_links.csv for the 54 technical papers with several categories. For the 23 additional papers with one active category and a direct test, use the central task in the extraction, such as giving advice or assigning a mark. Use the actual information flow for a particular mode. A different mode of the same software may make a different choice.

| Relation | Decision rule | Example |
| --- | --- | --- |
| same_action | The measure concerns the choice or output itself for the selected task in the relevant configuration. | S027 checks the alignment of quiz items with specified objectives. |
| intermediate | The test assesses a prerequisite operation or input used to make the decision. | S008 checks the diagnosis that informs the path. |
| downstream | The measure concerns events following that decision. | S144 measures knowledge after using the tutor. |
| other_task | The test uses a different task or configuration with no demonstrated connection to the selected decision. | S027 tests retrieval during chat. S167 measures repetition in other modes. |
| unclear | The available description leaves the connection uncertain. | S151 gives no clear account of how an updated prediction enters exercise selection. |

The measure_type field describes the evidence in that row. Each pair in this initial extraction keeps its principal_test_type from baseline/mechanism_audit.csv. The [technical test table](../data/survey_tests.csv) prioritizes all measured comparisons, including the goal mapping comparison in S038. This field describes the principal evidence for the pair, even when a second measure has a different design. S008 has diagnosis and planning measures. S024 has score agreement and a separate measure of feedback about rubric gaps. S038 has a goal-to-skill mapping and a separate rating of the learning materials against the goal. The initial task extraction prioritized the output measure over representation quality for S038. S134 has ranking and subsequent citation support. S163 has retrieval relevance and faithfulness in question answering. These observations account for the five additional rows. Overlapping outcomes count once per paper and mechanism. In S032 the same expert marks help evaluate both retrieval and scoring. Causal isolation of each input would require separate changes.

For the comparison of coverage on a common action, take all 40 papers marked all_linked in decision_links.csv, including papers with no direct tests. Count a category if at least one row for that pair is same_action. Compare with all its active categories. This yields 25 papers with none, 14 with some and one with all. The 15 papers with at least one match cover 16 of 103 active pairs. Of these 103 pairs, 35 have a direct test somewhere in the paper. Restricting the sample to input categories alone gives 13 of 38 papers, with 14 matches among 99 active pairs and 33 pairs tested somewhere. For the paper-level analysis any level 5 test counts, giving 10, 28 and two. The 14 papers marked subset_linked, separate or unclear remain in this 54-paper analysis. The initial task coding identified no common action for all documented categories in those 14 papers.

A rating must address the mechanism through a stated objective, criterion or reference for the selected output. S024 asks whether the advice gives a student a next step tied to a rubric gap. The judgment concerns feedback under a criterion. It cannot verify the learner estimate. S038 and S027 report specific ratings of goal alignment. In a separate sensitivity check, omitting S038 because it gives a single relevance rating for the overall occupational goal rather than coverage of individual skills leaves 14 of 40 papers. General relevance of suggested exercises (S067), overall coaching quality (S101) and path adaptability (S127) do not show whether the system applied its scoring rules or used its graph or learner estimate correctly. We require an explicit link to the category under study.

The [answer generation alternative](../data/answer_generation.csv) replaces passage selection with answering for all four shared actions that rank or select evidence for course questions. All six measures retain their original category. S134 has both a ranking result and a citation check, S135 has expert judgments of answers and S145 measures agreement with source text. The entity extraction test in S145 precedes both choices. S144 measures subsequent student knowledge under both definitions. Only S135 and S145 gain a match. The totals are 17/40 for the full group and 15/38 when restricted to inputs. S032 remains the only complete case under each alternative. These are separate sensitivity analyses.

## Applying the same rules to learner comparisons

Use learner=yes in the [survey dataset](../data/expanded_papers.csv) to identify the 57 papers reporting learner assessments. In the [comparison records](../data/comparison_scope.csv), main_learner identifies the 27 with S identifiers. The additional_learner group contains five instructional comparisons outside the survey. S077 illustrates how the comparison changes across two experiments. Neither supplies a learner score for the primary denominator.

1. A component comparison requires the same system and task, a continuing function in both arms and a change to the construction or use of a named input. Multiple operations can change within a module. For the narrow test requirement only one documented operation or setting can change.
2. The policy rule includes component comparisons. It also admits making guidance based on a named grounding mechanism available or unavailable in the same interactive environment for the same task. S061 and S169 withhold both strategy prompts and contingent feedback in the control group. Their samples may overlap. S096 keeps the lab and task and adds spoken questions with answers based on the learner's current activity. The comparison with video changes the environment and falls outside this rule. The policy_without_new_channel column excludes an added question service but retains prompts and feedback for activities learners could already initiate. This leaves three S papers instead of four.
3. Exclude a change of the complete adviser or delivery arrangement from both. In S053 the AI adviser is replaced by scripted game messages and panels. LearnLM changes who prepares and reviews messages. The same lessons in S130 and essay tasks in S132 did not establish continued access to the same interactive learning environment. Personality or format alone gives no evidence about the five grounding mechanisms.

Of the 57 papers reporting learner scores, 45 documented at least one active grounding category. Three papers compared components with learner scores (S144, R00504 and R00054). Only R00504 isolated a single change. The broader policy rule covers 12 papers, including these three. Among the S papers, 19 of 27 papers documented active grounding, S144 compared components and four met the policy rule.

The fifth form records single_module_comparison for additional studies at the policy level. The comparison file applies both definitions to the same conditions. The four qualifying additional papers retain the teaching function in both arms. These definitions concern the design, independently of the direction or significance of results. S077 varies cognitive scaffolding while both agents respond in simulation. The classroom comparison replaces the agent with a human facilitator.

The first five forms preceded the detailed analysis of action roles and individual measures. The sixth form covered the 40 common-action papers. Alternative choices of action, comparison rules and [instructional scope](instructional_scope.md) remain separate analytical decisions. The scripts check coverage and arithmetic.

## Source checks for decisions, comparisons and eligibility

The [fifth form](decision_review.csv) records 82 judgments across 68 distinct sources. A reviewer checked all items against the original sources. The form initially hid the AI-assisted suggestions. The reviewer viewed the suggestion for every item. The proposed and recorded categories can be compared descriptively. We did not estimate independent agreement.

| Category | Items | What the reviewer examined |
| --- | ---: | --- |
| links | 54 | Whether active categories informed a common action and which categories were linked |
| component | 16 | Whether a comparison varied an operation or setting, a module, or an insufficiently described configuration |
| outcome | 3 | Participation or practice in S077 and S134 and assisted assessment in S160 |
| boundary | 4 | S056 retained as infrastructure and three earlier exclusions of uncertain eligibility |
| external | 5 | Eligibility and whether a policy for one instructional function varied within the tutor |

The 68 sources comprise 60 S papers, three earlier exclusions and five comparison studies. A paper can contribute to several rows. The fifth form checked the listed classifications. The scope of the earlier forms remains as documented above. In particular, the human_verification_status field in the extraction file records the earlier checks. The provenance and assessment_method fields describe the preparation of the proposed classifications.

The primary answers and the five judgments about instructional policies matched the suggestions. For S088, the reviewer selected the graph and competency criteria for sequencing. The reviewer's note also described the use of mastery. The author confirmed that the learner model should be included. The pedagogical agent asks for a mastery estimate before selecting content (PDF pp. 11-13). The ontology and retrieval service are documented separately. The classification remains subset_linked.

The fields proposed_inputs, reviewer_inputs and final_inputs preserve these distinctions. The resolution field documents the author clarification and the handling of borderline eligibility. Blank input or module fields indicate that no such entry applies. Source locations and checksums identify the copies used. The shared file omits personal identifiers, free-text notes and timestamps. The original forms are preserved separately.

The wording of the extraction notes was also checked for references to the marking agents in S123, the denominator in S160, the test statistic in S140 and the retrieval level in S086.

## Assisted check of the 40 common-action papers

The [sixth form](assisted_action_review.json) covers the 40 papers initially marked all_linked. These are a subset of the 54 technical papers with several active categories. A reviewer confirmed checking each source, saw the suggested answers and applied the proposed set for every paper without editing it. The form offered a second interpretation in 15 cases. We did not obtain a second blinded judgment. This exercise cannot detect papers omitted from the original common-action group.

The file retains the source digest, selected interpretation, number of options, agent, action, roles, evidence locations, notes and measures. It omits the reviewer code, date, workstation paths and session data. The digest identifies a PDF for 39 papers. S168 used a local HTML reading copy of the publisher's chapter. The original form recorded confirmation at the paper level. It did not record an independent decision for each measure.

### Units and coverage

The [action file](../data/action_tests.csv) for the S papers has 69 records from 59 papers. Of these, 40 records concern 30 papers in the focused check. The other ten papers in the check had no direct test. The sixth form records 53 links between a measure and a category for those same 30 papers. It splits some outcomes and includes further evidence. For example, S080 supplies distinct results for identifying mistakes and judging guidance. One measure can also inform two categories. Never add the 53 records to the 69 or interpret the difference as a count of new experiments.

A role of input or both indicates information available before the decision. Output indicates an estimate produced by the decision without an earlier estimate. An unclear role does not establish active use. Count a category once per paper if one or more measures test it. For the selected action, restrict these measures to same_action. Complete coverage requires at least one qualifying test for each active category. For component comparisons of the action, the same row must have both type comparison and relation same_action.

### Differences affecting interpretation

- In S013 the teacher's stated theme and goal affect ranking (p. 7). The survey treated them as design guidance. The focused check counted an objective input. The paper remains in the matched set.
- In S168 the system selects portfolio documents for a learning event. The survey counted retrieval of records. The check found no clear evidence of a separate source of teaching materials in the pilot. Only the inferred difficulty remains active under this rule. S168 remains in the survey, but falls outside the 39 common-action papers in the check. S089 produces an estimate as its output. S055 reads and updates an existing estimate and therefore belongs to the input group.
- The survey assessed learner estimates and predictions or changes to the use of learner information. The focused check also credited the fit of an output to a supplied state or profile. Four additional learner categories qualify. S008 checks proposed paths against weak concepts in simulation, S024 rates initial guidance against the student's assessed knowledge and S038 rates personalization. In S027, the separate learner-state match analysis concerns tutoring. It does not evaluate quiz generation. A judgment of fit leaves the accuracy of the supplied profile open.
- In S077, the checked action is the response agent's contribution. Cognitive and emotion scores and ratings of the discussion follow this contribution. In S163, the relation between the relevance benchmark and personalized sequencing is unclear. Neither change adds a measure of the selected action.
- The ten records without a direct measure retain their reasons. The 53 recorded links include 23 on the selected action, 16 on earlier steps, nine on subsequent outcomes, four in other tasks and one unclear. Excluding S168 leaves 52 links. The 39 papers contribute 102 active paper and category pairs, of which 38 have a direct test and 18 have a test of the selected action.

### Comparing the same papers

The earlier task-level comparison distinguishes the original 40 and the 39 under the focused check from the same 38 papers with inputs from every category. In these 38 papers, the survey includes 99 active paper and category pairs. The focused check includes 100 because of the additional objective in S013. In both analyses, 28 papers have a test somewhere, 13 have a test of the selected action and five vary a component while measuring that action (S008, S031, S032, S126 and S134). Two papers cover every category across tasks under the survey rules (S032 and S127). The check adds S024 and S027. On the action itself, S032 qualifies in both and S024 qualifies when feedback fit is included.

Choosing answer generation for S134, S135, S144 and S145 adds S135 and S145 in both analyses, giving 15 of 38. In S134 ranking is an earlier operation and citation support concerns the answer. S144 measures subsequent student knowledge. Omitting only the goal rating for S038 leaves the personalization rating in the focused check. These alternative analyses use the recorded evidence and do not represent additional reviewer decisions.

The sixth form was restricted to the common-action papers. Its interpretations were not applied selectively to the full survey, figures or the paper-level sensitivity samples. The [analysis script](../analysis/check_assisted_actions.py) reproduces the comparisons from the two sets of records.


## Inputs and actions

The [decision rules](action_rules.md) require every active category to supply information to one decision. The [agent trace](agent_trace.csv) documents 64 of the 74 technical papers with several categories. The [eighth form](assisted_source_check_41.json) documents the remaining ten. The original task-level forms preserve the assisted answers as submitted.

## Coverage of the decision analysis

Eleven of the 65 papers identified through the [screening checks](reassessment.md) and 35 S papers document one decision using all inputs. Of the 46, 14 tested an input at that decision and four compared components. Among the S papers, the [sensitivity analysis](../data/input_sensitivity.csv) compares 13 of 38 under the task rule with 10 of 35 under the decision rule. Only the decision rule requires the first shared choice by the responsible agent.

## Seventh form and level of access

The [assisted author check](author_source_check.json) covers a purposive set of 26 papers in full text (15 from the S papers and 11 from the reassessment) and ten abstract-only eligibility records. The author confirmed the suggested categorical answers. The free text in the form records the submitted wording, including qualifications and questions about interpretation. The answer fields omit the reviewer identifier, worksheet codes, timestamps and empty private notes. The PDF hashes identify the copies linked in the worksheet. The access level reflects the author's declaration. The assisted forms do not provide independent judgments for an agreement estimate.

Each answer gives the decision, source location, rationale, outcome and remaining uncertainty. Full-text records also specify the actor, action, order of operations, roles and measures. The 43 measure records are links between an input and a result. They can repeat one outcome across several inputs and overlap earlier extractions. Use [the decision rules](action_rules.md) to link them to the task-level and decision-level counts. The ten partial-access answers give reasons for leaving eligibility unresolved. None contributes to the eligible set.


## Eighth form and level of access

One author recorded full-text checks for all 41 entries on the [eighth form](assisted_source_check_41.json). The author viewed and used the proposed answers for each paper. The final answers matched the suggestions in every case. The file preserves the selected fields, group, source links, locations and assistance status. Personal identifiers, local paths and timing details are omitted.

The first group covers seven changes in input or decision classification. The second covers five additional papers with direct tests. The other 29 decisions concern eligibility and coding for 15 papers from the metadata check and 14 from the targeted assessment. All 41 papers are in the survey. The paper-level decision concerns the first operation using all active inputs. When no such operation is documented, the trace can still identify a subset of inputs at one step. The codes test and comparison refer only to the common decision. A dash means no qualifying evidence at that step.

The common field retains the submitted answer unclear for R00839 and R01181. The binary field in the analysis tables indicates whether joint use is documented. Both uncertain cases fall outside the positive count. The contrast field distinguishes a single operation, a module and broader policy changes. The broader policy count includes the component comparisons.

## Ninth form and scope of the author check

One author recorded a source check for each of the [65 papers with R identifiers](../data/author_coding_65.json). The form supplied proposed classifications, evidence locations and assessment records. The author confirmed the proposed fields and all 53 assessment rows. The check covered architecture and context, educational purposes, grounding levels and test types, design and additional outcomes. It also covered the six appraisal domains for 30 papers and workflow evidence for three. Existing decisions on eligibility and the first action using all inputs were retained.

Seven entries have author notes. Six also have a correction flag (R00034, R00127, R00128, R00497, R00504 and R00580). R00133 has a note only. These flags refer to interpretation and reporting. In R00497, Table 6 includes 13 participants in the patient role in the comprehension analysis, with groups of five, four and four. The survey uses this denominator. The screening description of 15 participants remains in the source ledger for provenance.

The file preserves the wording of the selected fields, including questions about uncertain evidence. The flags `fields_changed` and `measures_changed` compare the selections with the suggestions. A source check with visible suggestions does not provide an independent agreement estimate.

## Coverage of the agent decision checks

Apply [the agent-level rules](action_rules.md) to the technical papers with several categories. The earlier forms retain their original scope. The [coverage table](../data/verification_scope.csv) records coverage by forms 7 and 8 separately and counts each paper once in the combined column. The forms cover 41 of the 74 papers, including 30 of the 46 with a common decision, all 14 with a test at this step and all four with a component comparison. Blank prior_common and changed values identify papers without a previous decision code. The ninth form addressed paper-level coding and assessment records, so it leaves these counts unchanged.
