# Linking evidence to an educational decision

## Units

Use the paper for selection and the paper plus input for the grounding table. R means selecting existing resources, including exercises. G means graph relations, O an ontology, L a learner representation and C an objective, criterion or competency. A dash records no qualifying evidence under the specified rule. A no in the delayed field means no qualifying follow-up result was identified. It does not establish that no follow-up took place.

## Procedure

1. Determine the categories used or directly evaluated anywhere in the system. Keep papers with technical outputs and at least two active categories for decision tracing. Of the 233 papers, 150 reported technical outcomes. Of these, 74 used multiple categories, including 54 from the detailed subset and 20 from the reassessed records.
2. Trace the choice, responsible agent, prior state, message and information used at each step. A stored item bank can supply R even when the prompt contains no retrieved text. Distinguish this from the architectural feature of an external retrieval service. The latter remains undocumented in S068.
3. Accept transferred information only when the receiving agent uses it. A diagnosis can carry L while leaving the rubric C behind. Count a transformed objective only if the downstream representation preserves it. Keep an estimate created by a step separate from an estimate read before that step. A joint choice qualifies only when no agent has already used all inputs for an earlier decision.
4. Select the earliest step with all inputs. A specified input can qualify in a design even when a demonstration omits the dependency. Record that limitation. Unknown links do not qualify. If no such step qualifies, record the strongest documented subset separately.
5. Link a direct measure to this step only if a criterion addresses the input in the selected output or the comparison changes the input or its operation and measures that output. Downstream agreement, upstream accuracy and tests in other tasks remain separate. Count a signal change within a joint ranking term once for the operation. Do not infer the effect of either signal separately.
6. Count a component comparison at the selected decision when a contrast varies the input or its operation while retaining the same function and measures the resulting choice or output. A paper with more than one eligible contrast counts once. Four of the 46 papers with a shared decision meet this criterion.

For the detailed subset, we also counted component comparisons anywhere in the system. Use the most specific change that retains the function. An isolated setting can combine signals. S134 qualifies for a single operation, as does the goal mapping contrast in S038. Considering every eligible contrast gives 13 of 54 papers with several inputs, including four single operations. Restricting the count to the initially selected tests gives 12 of 54. Among the 99 technical papers with at least one active category, 17 compared components and five varied a single operation.

## Examples and scope

S020 generates the question before checking it. S067 and S137 pass weaknesses to the next agent without a documented transfer of criteria. S045 gives an explicit retrieval specification in Equation 7. S068 and R00071 select items from an existing bank. R00486 specifies the use of both textbook and learner information in a tutoring response. See agent_trace.csv for the seven changes, other choices, sources and uncertainties.

At the selected decision, S032, S134 and R00305 vary retrieval. R00622 changes simulated learner profiles while holding mastered rules fixed. Its prompt comparison concerns a different experimental manipulation.

For comparisons with learner scores, both conditions must retain the instructional function. S144, R00504 and R00054 qualify. In Guru (R00504), 155 sessions in the gaze group were excluded. The remaining exposure groups do not preserve randomized assignment. R00054 compares a tutor with and without a fuzzy module. Requiring a description of the alternative estimator leaves two qualifying comparisons in 57 papers reporting learner scores.

## Source checks for the decision analysis

The [agent trace](agent_trace.csv) records the choices and evidence for 64 of the 74 technical papers with several inputs. The [eighth form](assisted_source_check_41.json) documents the remaining ten within its 29 eligibility checks. It also covers seven changes in classification and five further direct tests outside form 7. The [coverage table](../data/verification_scope.csv) identifies the papers checked on each form. For S067, the author confirmed G and L at the practice step. The system uses R, G, L and C across its operations, but the transfer of C to the practice module remains undocumented.

S020 reports paired judgments of item quality and validator acceptance. The primary count requires a reported result for the selected output. Counting alignment reconstructed from the joint cells gives one additional test of C. S067 shows a retrieval path to generation without specifying the material transmitted. S045 and R00486 describe joint use in the design. The experiments do not establish joint use in a particular run.

R00441 Table 3 measures whether advice targets requested processes and avoids processes a student has already mastered. Its parser test in Table 2 is separate. R00305 Figure 6b measures performance during simulated interviews. The retrieval comparison in Table 2 uses separate questions. R00992 specifies a learner model for selecting challenges. R00411 describes a stored emotional state but leaves its effect on the choice unclear.

The initial task extraction and author form are reproduced separately from the reconciled agent analysis. See the [package instructions](../README.md) for the corresponding scripts and tables.
