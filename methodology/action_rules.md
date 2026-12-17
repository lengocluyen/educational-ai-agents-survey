# Linking evidence to an educational decision

## Units

Use the paper for selection and the paper plus input for the grounding table. R means selecting existing resources, including exercises. G means graph relations, O an ontology, L a learner representation and C an objective, criterion or competency. A dash records no qualifying evidence under the specified rule. A no in the delayed field means no qualifying follow-up result was identified. It does not establish that no follow-up took place.

## Procedure

1. Determine the categories used or directly evaluated anywhere in the system. Keep papers with technical outputs and at least two active categories for decision tracing. Of the 233 papers, 150 reported technical outcomes. Of these, 74 used multiple categories.
2. Trace the choice, responsible agent, prior state, message and information used at each step. A stored item bank can supply R even when the prompt contains no retrieved text. Distinguish this from the architectural feature of an external retrieval service. The latter remains undocumented in S068.
3. Accept transferred information only when the receiving agent uses it. A diagnosis can carry L while leaving the rubric C behind. Count a transformed objective only if the downstream representation preserves it. Keep an estimate created by a step separate from an estimate read before that step. A joint choice qualifies only when no agent has already used all inputs for an earlier decision.
4. Select the earliest step with all inputs. A specified input can qualify in a design even when a demonstration omits the dependency. Record that limitation. Unknown links do not qualify. If no such step qualifies, record the strongest documented subset separately.
5. Link a direct measure to this step only if a criterion addresses the input in the selected output or the comparison changes the input or its operation and measures that output. Downstream agreement, upstream accuracy and tests in other tasks remain separate. Count a signal change within a joint ranking term once for the operation. Do not infer the effect of either signal separately.
6. Count a component comparison at the selected decision when a contrast varies the input or its operation while retaining the same function and measures the resulting choice or output. A paper with more than one eligible contrast counts once. Four of the 46 papers with a shared decision meet this criterion.

Across the 134 technical papers with at least one active input, 28 reported a component comparison in at least one task. Among the 74 with multiple active inputs, 18 did so. The [test table](../data/survey_tests.csv) records a comparison once per paper and mechanism. Count distinct paper identifiers for paper totals. Use [evaluation coverage](../data/survey_coverage.csv) to distinguish partial and complete testing. Requiring the comparison at the first shared decision gives four papers among 46.

## Examples and scope

S020 generates the question before checking it. S067 and S137 pass weaknesses to the next agent without a documented transfer of criteria. S045 gives an explicit retrieval specification in Equation 7. S068 and R00071 select items from an existing bank. R00486 specifies the use of both textbook and learner information in a tutoring response. The decision field in the [evidence file](../data/evidence.json) identifies the source, rationale and any uncertainty.

At the selected decision, S032, S134 and R00305 vary retrieval. R00622 changes simulated learner profiles while holding mastered rules fixed. Its prompt comparison concerns a different experimental manipulation.

For comparisons with learner scores, both conditions must retain the instructional function. S144, R00504 and R00054 qualify. In Guru (R00504), 155 sessions in the gaze group were excluded. The remaining exposure groups do not preserve randomized assignment. R00054 compares a tutor with and without a fuzzy module. Requiring a description of the alternative estimator leaves two qualifying comparisons in 57 papers reporting learner scores.

## Other decision boundaries

S020 reports paired judgments of item quality and validator acceptance. The primary count requires a reported result for the selected output. Counting alignment reconstructed from the joint cells gives one additional test of C. S067 shows a retrieval path to generation without specifying the material transmitted. S045 and R00486 describe joint use in the design. The experiments do not establish joint use in a particular run.

R00441 Table 3 measures whether advice targets requested processes and avoids processes a student has already mastered. Its parser test in Table 2 is separate. R00305 Figure 6b measures performance during simulated interviews. The retrieval comparison in Table 2 uses separate questions. R00992 specifies a learner model for selecting challenges. R00411 describes a stored emotional state but leaves its effect on the choice unclear.
