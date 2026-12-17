# Provenance of the screening records and survey variables

Use the [selection table](../data/selection_flow.csv) for the original collection in Figure 1. The files below describe how we checked a subset of the search records. The 65 eligible papers from these checks are included in the 213 from that collection. Their R identifiers link to the [survey coding table](../data/survey_coding.csv).

## Record groups in the screening history

| Record group | Assessed | Included | Excluded or linked versions | Unresolved |
| --- | ---: | ---: | ---: | ---: |
| [Early screening](screening_reassessment.csv) | 141 | 36 | 95 | 10 |
| [Bibliographic exclusions](metadata94.csv) | 94 | 15 | 25 | 54 |
| [Targeted checks of adaptive support](priority24.csv) | 24 | 14 | 6 | 4 |
| Total | 259 | 65 | 126 | 68 |

The [stage counts](../data/selection_stages.csv) distinguish 84 full texts, 144 abstracts and 31 metadata records. Four linked versions have a separate duplicate code in the early ledger. Two linked versions are among the 25 exclusions in the metadata ledger. The [retrieval crosswalk](initial_135.csv) connects the 94 bibliographic exclusions and 41 initially unavailable records by database rank. The bibliographic ledger preserves the 73 cases with no recorded reason.

For Figure 1 we used the final eligibility status of the 84 full texts and included the 65 other unresolved records in the group without usable text. R00008 and R00565 were already in the selection file. The consolidated table counts each once. Of the 68 entries marked unresolved in the three ledgers, only R00388, R00494 and R00735 had an available text and an unresolved eligibility decision.

## Sampling procedure

The early exclusion screen retains 1,160 original records. Subtract the 23 previous title checks, two links to included papers, 95 records outside the publication period and six separately read full texts. The abstract file then contains 1,034 records. The six full texts qualify and enter the combined analysis exactly once.

All 65 records marked same_sentence were examined. Among the 969 other records we sampled ten within each of seven groups. For records marked missing, use missing_ followed by the queue in early_exclusion_screen.csv. For all others use priority_group from abstract_triage.csv. Sort each stratum by the ascending hexadecimal SHA-256 digest of the UTF-8 bytes of KAIS-AGE-2026-12-16| followed immediately by the original identifier, for example R00044. Take the first ten. The selection detects possible omissions in each group and is not proportional to group size. Of the 899 remaining records, we selected 24 with indications of adaptive support for assessment. The [queue](../data/priority_queue.csv) lists 875 records without a new eligibility assessment. The selection of 24 cannot estimate eligibility in the remaining group.

## Decisions and sources

The screening ledgers generally retain the indexed title and year. Use citation_year in the survey dataset for Figure 2. For the targeted group, [priority_versions.csv](priority_versions.csv) records the cited year separately from the indexed year. The citation key identifies the version summarized in Online Resource 1. The source URL and locator provide the material examined. A full_text entry means a text was available and its relevant sections could be consulted. Some review articles were identifiable from the article type and abstract at the beginning of that text. Metadata can identify a retraction, duplicate, ineligible publication type or a clearly unrelated domain. An abstract can establish an out-of-scope task. Plausible systems without sufficient evidence remain unresolved. Empty analytical fields on these rows mean that the record is outside the quantitative analysis. When full text was available but evidence remained insufficient, the decision still required adjudication. Lack of access alone did not establish ineligibility.

R00276, R00316, R01244 and R00518 were linked to other versions during screening. R00037 matches the patient education trial in S010. R00360 extends S035 with the same participants, learning task and measures. Figure 1 counts R00037 and R00360 as linked versions at full-text assessment. In contrast, R00127 and R00183 concern different fractions topics and samples.

## Fields and denominators

All 233 papers have architecture, educational purpose, design, grounding and evaluation codes. The [survey coding table](../data/survey_coding.csv) adds these fields to the paper-level decisions in [expanded_papers.csv](../data/expanded_papers.csv). The [action rules](action_rules.md) define how tests relate to the selected decision. Use the [assessment table](../data/survey_assessments.csv) for individual measures and the [coding guide](coding_guide.md) for the six appraisal domains.

* R means resource retrieval, G knowledge graph, O ontology, L learner model and C objective, criterion or competency. A vertical bar separates categories. A dash records no qualifying evidence under the stated rule. It does not assert that a feature was absent. The same applies to a negative result for a reported assessment or delay.
* Active means documented operational use or direct testing. Tested refers to a test of that category anywhere. Technical includes benchmark and human ratings of system outputs. A worked example without a separate measure does not qualify.
* Common requires a technical result, at least two active categories and an identified decision using every category as a prior input. A question mark in shared_action leaves the link uncertain and outside the decision denominator. A dash also covers cases outside the multi-input technical group. Action tests and changes apply only to qualifying decisions. The specific decision may be unevaluated even when a benchmark tests an earlier operation.
* Learner means a reported result on a human knowledge, skill or assessed product task. A separate follow-up after the initial assessment qualifies as delayed. Delayed no means that no separate follow-up score was documented. The column does not impute immediate testing. Counts of active inputs with learner scores refer to co-occurrence in the paper. R00044 illustrates why the mechanism need not have been present in the learner experiment.
* Learner comparison is exclusive in the file. Narrow means one changed operation or information source, module means a component serving one retained function, and policy adds access to adaptive guidance in the same environment. Component totals combine narrow and module. Broader totals include all three. None denotes no qualifying comparison with a score. A technical change and an unrelated student test cannot count as a comparison with learner scores.

## Decisions that affect interpretation

R00128 changes monitoring and checks alongside the curriculum. The policy rule includes it. Counting curriculum delivery as one broad module gives four instead of three comparisons in 57 papers with learner scores. R00133 changes the tutor and how it chooses tasks and hints. R00702 changes access to two teaching roles during the same vocabulary game. R01223 enables a feedback coach. R00504 retains the intervention and changes the source of the trigger. Its learning models excluded experimental sessions with no intervention. The comparison design and the strength of the learning inference are separate questions.

In R00161, the reference tags check earlier questions selected for review. Prediction accuracy separately tests the estimate of correctness. R00238 measures fit to supplied profiles. In R00622, the confused pair changes across otherwise matched profiles within a simulation. The separate classroom quiz compares original and revised items. Excluding this classroom outcome gives 56 papers with learner scores, five delayed assessments and three component comparisons. The simulation remains in the technical analysis. The planning description for R00422 leaves the link uncertain. For R00486 the tutoring response explicitly combines learner progress and textbook evidence retrieved through a graph. That separate action qualifies in the agent trace. R00071 also uses resource retrieval because its simulated activities come from a bank.

The [seventh form](author_source_check.json) covers 11 of the 36 papers from the early screening ledger in full text and all ten unresolved cases at abstract level. The 11 include all six first cases. Four of the 11 met the technical and shared-decision criteria. R00127, R00283 and R00453 describe a shared step but have no technical outcome. Those steps are retained in the form. The other four full texts have a single active category. Among the ten unresolved records, eight came from the priority group and two from the stratified sample. All ten fall in the group without usable text in Figure 1.

Of the 46 papers identifying a common decision, four varied an input at that decision (S032, S134, R00305 and R00622). Ten of the 46 reported learner scores. Only R00305 and R00622 both tested an input at the decision and reported learner scores. In R00305 the retrieval test used separate questions from the student interviews. In R00622 the model test used simulated profiles and the classroom comparison involved different quiz items. Neither measured learner performance under the component comparison.

## Source checks and sensitivity analysis

The [eighth form](assisted_source_check_41.json) records author checks of 41 full texts. It covers the 15 papers from bibliographic exclusions and 14 from targeted checks, along with seven changed classifications and five further tests. All 29 papers met the eligibility criteria. Appendix B omits them together in the sensitivity_204 row of [expanded_counts.csv](../data/expanded_counts.csv). The separate excluding_targeted_routes row omits five title checks and 19 papers from OpenAlex.

The [verification table](../data/verification_scope.csv) identifies 41 of the 74 technical papers with multiple inputs checked on form 7 or 8. Of the 46 papers documenting a common decision, the forms cover 30, including all 14 with an input test at that step and all four with a component comparison. Form 8 includes 22 of these 74 technical papers. The remaining entries on form 8 were eligibility checks outside this group.

The [ninth form](../data/author_coding_65.json) records the source checks for the 65 R papers. The author confirmed classifications and 53 assessment rows. Six of seven notes carry a correction flag. In R00497, use the 13 participants with comprehension results in Table 6. The earlier account of 15 participants in the screening ledger is retained for comparison. These notes leave eligibility unchanged.
