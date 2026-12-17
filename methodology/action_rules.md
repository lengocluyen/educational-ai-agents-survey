# Linking evidence to an educational decision

## Units

Use the paper for selection and the paper plus input for the grounding table. R means selecting existing resources, including exercises. G means graph relations, O an ontology, L a learner representation and C an objective, criterion or competency. A dash records no qualifying evidence under the specified rule. A no in the delayed field means no qualifying follow-up result was identified. It does not establish that no follow-up took place.

## Procedure

1. Determine the categories used or directly evaluated anywhere in the system. Keep papers with technical outputs and at least two active categories for decision tracing. Of the 258 papers, 167 reported technical outcomes. Of these, 85 used multiple categories.
2. Trace the choice, responsible agent, prior state, message and information used at each step. A stored item bank can supply R even when the prompt contains no retrieved text. Distinguish this from the architectural feature of an external retrieval service. The latter remains undocumented in S068.
3. Accept transferred information only when the receiving agent uses it. A diagnosis can carry L while leaving the rubric C behind. Count a transformed objective only if the downstream representation preserves it. Keep an estimate created by a step separate from an estimate read before that step. A joint choice qualifies only when no agent has already used all inputs for an earlier decision.
4. Select the earliest step with all inputs. A specified input can qualify in a design even when a demonstration omits the dependency. Record that limitation. Unknown links do not qualify. If no such step qualifies, record the strongest documented subset separately.
5. Link a direct measure to this step only if a criterion addresses the input in the selected output or the comparison changes the input or its operation and measures that output. Downstream agreement, upstream accuracy and tests in other tasks remain separate. Count a signal change within a joint ranking term once for the operation. Do not infer the effect of either signal separately.
6. Count a component comparison at the selected decision when a contrast varies the input or its operation while retaining the same function and measures the resulting choice or output. A paper with more than one eligible contrast counts once. Five of the 53 papers with a shared decision meet this criterion.

Across 150 technical papers with at least one active input, 35 reported a component comparison in at least one task. Among the 85 with several active inputs, 23 did so. The [test table](../data/survey_tests.csv) records a comparison once per paper and mechanism. Count distinct paper identifiers for paper totals. Five of 53 papers compared components at the first shared decision.

### Variation of individual mechanisms

For the primary comparison count, credit each mechanism whose operation or representation is explicitly replaced or removed. A change to one ranking operation can combine several input signals. S134 adds a context term to the ranker. Its retrieval comparison does not manipulate the objective representation or learner model separately. In R01037, by contrast, the curriculum ablation removes both the decomposition of objectives and construction of prerequisite relations.

The [separate-variation check](../data/independent_variation.csv) covers all 42 paper–mechanism pairs with a comparison. Code yes when at least one comparison in the same task changes an operation or source for the named mechanism, holding other grounding mechanisms and instructional functions fixed. Substeps within the same function can change together. Code no when the comparison changes multiple functions or mechanisms together, and unclear when the controls are inadequately described. Count only yes for Table B2. Each mechanism can qualify through a different comparison. This sensitivity applies anywhere in the paper. It does not imply a test at a particular decision.

In AIPatient (R00305), the retrieval agent changes under the same graph. The additional baseline removes the graph and retrieval together. Only retrieval satisfies the separate-variation rule. In R00566, the graph perturbation concerns prediction. The question-selection comparison leaves access to the same learner information unclear. These additional classifications are AI-assisted.

## Examples and scope

S020 generates the question before checking it. S067 and S137 pass weaknesses to the next agent without a documented transfer of criteria. S045 gives an explicit retrieval specification in Equation 7. S068 and R00071 select items from an existing bank. R00486 specifies the use of both textbook and learner information in a tutoring response. The decision field in the [evidence file](../data/evidence.json) identifies the source, rationale and any uncertainty.

At the selected decision, S032, S134, R00305 and R00566 vary resource selection. R00566 compares the questions assigned under three policies. Figure 7 relates difficulty to proficiency. R00622 illustrates different predicted distractors for two profiles with shared mastered rules on item Q15. Its prompt comparison concerns a different experimental manipulation.

For comparisons with learner scores, both conditions must retain the instructional function. S144, R00504 and R00054 qualify. In Guru (R00504), 155 sessions in the gaze group were excluded. The remaining exposure groups do not preserve randomized assignment. R00054 compares a tutor with and without a fuzzy module. Requiring a description of the alternative estimator leaves two qualifying comparisons in 62 papers reporting learner scores.

## Other decision boundaries

S020 reports paired judgments of item quality and validator acceptance. The primary count requires a reported result for the selected output. Counting alignment reconstructed from the joint cells gives one additional test of C. S067 shows a retrieval path to generation without specifying the material transmitted. S045 and R00486 describe joint use in the design. The experiments do not establish joint use in a particular run.

For a learner input, count an output measure that checks a specific property of the learner record, such as a match between proficiency and exercise difficulty or advice on a named process already mastered. A contrast changing the profile while retaining the decision also qualifies. Checking the accuracy of the learner representation itself concerns a different operation. S024 reports an overall appropriateness judgment for initial guidance and a separate rubric-gap measure. We count the latter for C. Including the overall judgment for L changes the learner count from 3/32 to 4/32, complete coverage from 2/53 to 3/53, and tested pairs from 19/133 to 20/133. Both rules give 16/53 papers with any test. The 38 matched tasks in Appendix B form a separate comparison.

The 53 decisions include explicit designs. A system-level implementation code alone cannot establish that an individual run used all inputs. Omitting S045, R00486, S027 and R01025 leaves 15 papers with a decision test and five component comparisons among 49. This check is illustrative. Joint execution was not independently verified for all 49 remaining papers. S027 reports an objective-alignment test but leaves the learner input implicit in the worked example. R01025 specifies a vocabulary resource for an A1 task without a trace of level selection. For R01005 the decision code covers the revised routing. Section 5.10 describes transfer of solution details in the original configuration.

R00441 Table 3 measures whether advice targets requested processes and avoids processes a student has already mastered. Its parser test in Table 2 is separate. R00305 Figure 6b measures performance during simulated interviews. The retrieval comparison in Table 2 uses separate questions. R00992 specifies a learner model for selecting challenges. R00411 describes a stored emotional state but leaves its effect on the choice unclear.

## Input transfer and comparison boundaries

In Hierarchical Pedagogical Oversight (S080), the final evaluator uses the winning argument and an analysis of its weaknesses. The critics receive a briefing about the learner. We counted learner information as reaching the evaluator through the debate, but the final prompt does not identify which details were preserved. Excluding this case from the common-decision analysis gives 15 of 52 decisions with a test and five component comparisons.

KA-RAG (S135) varies graph access in Table 3. It does not specify a change to the entity types, constraints or relation directions. The primary comparison therefore applies to the graph alone. Because the graph query depends on the schema, removing graph access does not keep the use of that schema fixed. The contrast fails the separate-variation rule. Answer accuracy is measured downstream of resource selection.

Of the 42 pairs with component comparisons, 29 varied a mechanism separately. The 85 technical papers with several mechanisms contribute 30 of the 42 pairs from 23 papers. Of these 30 pairs, 19 varied a mechanism separately, seven changed several mechanisms or functions, and four lacked enough information. Each paper contributes once to the corresponding coverage row. The finance tutor S144 measures student scores in two retrieval conditions but does not measure selected passage quality under those conditions. No comparison among the five at the selected decision provided both measures.
