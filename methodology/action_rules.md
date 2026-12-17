# Linking evidence to an educational decision

## Units

Use the paper for selection and the paper plus input for the grounding table. R means selecting existing resources, including exercises. G means graph relations, O an ontology, L a learner representation and C an objective, criterion or competency. A dash records no qualifying evidence under the specified rule. A no in the delayed field means no qualifying follow-up result was identified. It does not establish that no follow-up took place.

## Procedure

1. Determine the categories used or directly evaluated anywhere in the system. Keep papers with technical outputs and at least two active categories for decision tracing. Of the 242 papers, 156 reported technical outcomes. Of these, 78 used multiple categories.
2. Trace the choice, responsible agent, prior state, message and information used at each step. A stored item bank can supply R even when the prompt contains no retrieved text. Distinguish this from the architectural feature of an external retrieval service. The latter remains undocumented in S068.
3. Accept transferred information only when the receiving agent uses it. A diagnosis can carry L while leaving the rubric C behind. Count a transformed objective only if the downstream representation preserves it. Keep an estimate created by a step separate from an estimate read before that step. A joint choice qualifies only when no agent has already used all inputs for an earlier decision.
4. Select the earliest step with all inputs. A specified input can qualify in a design even when a demonstration omits the dependency. Record that limitation. Unknown links do not qualify. If no such step qualifies, record the strongest documented subset separately.
5. Link a direct measure to this step only if a criterion addresses the input in the selected output or the comparison changes the input or its operation and measures that output. Downstream agreement, upstream accuracy and tests in other tasks remain separate. Count a signal change within a joint ranking term once for the operation. Do not infer the effect of either signal separately.
6. Count a component comparison at the selected decision when a contrast varies the input or its operation while retaining the same function and measures the resulting choice or output. A paper with more than one eligible contrast counts once. Four of the 49 papers with a shared decision meet this criterion.

Across the 140 technical papers with at least one active input, 29 reported a component comparison in at least one task. Among the 78 with multiple active inputs, 19 did so. The [test table](../data/survey_tests.csv) records a comparison once per paper and mechanism. Count distinct paper identifiers for paper totals. Use [evaluation coverage](../data/survey_coverage.csv) to distinguish partial and complete testing. Requiring the comparison at the first shared decision gives four papers among 49.

## Examples and scope

S020 generates the question before checking it. S067 and S137 pass weaknesses to the next agent without a documented transfer of criteria. S045 gives an explicit retrieval specification in Equation 7. S068 and R00071 select items from an existing bank. R00486 specifies the use of both textbook and learner information in a tutoring response. The decision field in the [evidence file](../data/evidence.json) identifies the source, rationale and any uncertainty.

At the selected decision, S032, S134 and R00305 vary resource selection. The alternative calculation in [the eligibility check](eligibility_sensitivity.csv) considers a fourth resource-selection comparison in R00566. Its policy comparison concerns questions assigned by the system. The change in selection method did not isolate the effect of a learner profile. R00622 illustrates different predicted distractors for two profiles with shared mastered rules on item Q15. Its prompt comparison concerns a different experimental manipulation.

For comparisons with learner scores, both conditions must retain the instructional function. S144, R00504 and R00054 qualify. In Guru (R00504), 155 sessions in the gaze group were excluded. The remaining exposure groups do not preserve randomized assignment. R00054 compares a tutor with and without a fuzzy module. Requiring a description of the alternative estimator leaves two qualifying comparisons in 61 papers reporting learner scores.

## Other decision boundaries

S020 reports paired judgments of item quality and validator acceptance. The primary count requires a reported result for the selected output. Counting alignment reconstructed from the joint cells gives one additional test of C. S067 shows a retrieval path to generation without specifying the material transmitted. S045 and R00486 describe joint use in the design. The experiments do not establish joint use in a particular run.

For a learner input, count an output measure that checks a specific property of the learner record, such as a match between proficiency and exercise difficulty or advice on a named process already mastered. A contrast changing the profile while retaining the decision also qualifies. Checking the accuracy of the learner representation itself concerns a different operation. S024 reports an overall appropriateness judgment for initial guidance and a separate rubric-gap measure. We count the latter for C. Including the overall judgment for L changes the learner count from 2/31 to 3/31, complete coverage from 2/49 to 3/49, and tested pairs from 17/123 to 18/123. Both rules give 15/49 papers with any test. The 38 matched tasks in Appendix B form a separate comparison.

The 49 decisions include explicit designs. A system-level implementation code alone cannot establish that an individual run used all inputs. Omitting S045, R00486, S027 and R01025 leaves 14 papers with a decision test and four component comparisons among 45. This check is illustrative. Joint execution was not independently verified for all 45 remaining papers. S027 reports an objective-alignment test but leaves the learner input implicit in the worked example. R01025 specifies a vocabulary resource for an A1 task without a trace of level selection. For R01005 the decision code covers the revised routing. Section 5.10 describes transfer of solution details in the original configuration.

R00441 Table 3 measures whether advice targets requested processes and avoids processes a student has already mastered. Its parser test in Table 2 is separate. R00305 Figure 6b measures performance during simulated interviews. The retrieval comparison in Table 2 uses separate questions. R00992 specifies a learner model for selecting challenges. R00411 describes a stored emotional state but leaves its effect on the choice unclear.
