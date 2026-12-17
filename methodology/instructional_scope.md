# Earlier instructional-use analysis for the 168 papers with S identifiers

This exploratory analysis used AI assistance to examine how a requirement for direct support of teaching, learning or assessment affected the 168 S papers. Its results describe this historical set. The [survey coding table](../data/survey_coding.csv) covers all 233 papers under the main eligibility rule.

## Rule

Identify the main system or procedure under investigation from the stated purpose, operation and output. Use a paper as the unit. Count a proposed function if the design says how an input guides that function. A demonstration, an offline evaluation or synthetic participants can suffice for this purpose. No learning benefit or deployment is assumed.

Retain a paper when the focal procedure selects, prepares, evaluates or delivers instructional material, questions, practice, dialogue, specific feedback, an assessment of learner work, or a recommendation tied to a particular teaching decision. A practice simulation serving a learner, a teacher-facing tool, and a tutoring policy tested against simulated students can each satisfy this rule.

Exclude the paper from this sensitivity only if its focal product falls into one of three groups.

1. **Research simulations.** The product is synthetic learner behavior, a simulated classroom, a dialogue corpus or a benchmark of models in simulated roles. Rating realism or playing the simulated student does not establish an instructional use. A tutor embedded only to exercise the simulation does not by itself change the classification.
2. **Supporting infrastructure.** The procedure ends with a graph, tags, message processing or model-quality labels. The account gives no specific instructional use of that output. Voting on a nominated exercise, validating an item for a practice pool and identifying an error for feedback are specific uses.
3. **Institutional information.** The service answers general campus or policy queries with no specified instructional task or guidance based on learner progress.

Use the output and intended use of the focal procedure before considering the outcome studied. For example, SmartTutor selects exercises under prerequisite constraints and is tested in simulation. AgentSchool generates simulated classrooms to investigate their dynamics. This distinction requires judgment. The alternatives below show what happens when the borderline is moved.

## Records and source verification

The screen covered S001 through S164 and S166 through S169 in the earlier coding. S165 was previously removed. For each paper the screen used the implementation, purpose and intended user in data/review_extraction.json, data/architecture_context.json and data/educational_purposes.json. The latter two files help identify candidates for closer inspection. A purpose or user label alone does not determine the decision.

The [companion file](instructional_scope.csv) contains one row per paper and four historical exclusions for comparison. Records marked as an AI screen carry the original description and location. Checksums for these rows come from the release inventory, with missing values left blank. Records marked as AI source checks were examined in the original PDFs at the specified locations. For these 29 records the SHA-256 digest of the local copy matched the source inventory or review sheet. Page numbers count from the first PDF page. This was a targeted source check, without re-extracting the entire corpus.

The source checks cover S005, S007, S011, S018, S023, S031, S036, S039, S040, S044, S050, S055, S056, S069, S073, S076, S079, S080, S082, S086, S102, S111, S113, S133, S167, U005, XH007, XH010 and XH011. The local references for the three XH records and S056 came from the decision worksheet. U005 came from the author worksheet. For S133 the file matching the recorded checksum is study157.pdf. File numbering alone does not identify the study.

## Restricted sample

The following 11 papers fall outside the instructional subset.

- Research simulations or benchmarks / S005, S007, S031, S040, S044, S055, S076.
- Supporting infrastructure / S023, S056, S080.
- Institutional information / S079.

All other included papers remain. We applied the same rule to the four outside records. None qualified under the restricted rule. Reproduce the sample by selecting the rows where historical_sample equals included and decision equals retain, joining record_id to study_id. Count mechanism levels 4 or 5 as active and level 5 as a direct test. A technical paper reports technical_output. For papers with two or more active categories, compare the number of direct tests with the number of active categories and join data/decision_links.csv on study_id for all_linked. Keep one count per paper. Count pairs separately from data/mechanism_audit.csv after applying the technical filter.

| Population | Original | Restricted |
| --- | ---: | ---: |
| Papers | 168 | 157 |
| Technical outputs | 111 | 100 |
| Technical outputs and at least one active category | 99 | 90 |
| Directly tested pairs / active pairs in these technical papers | 64/194 | 58/182 |
| Technical papers with multiple active categories | 54 | 51 |
| No / partial / complete coverage | 18 / 34 / 2 | 17 / 32 / 2 |
| All active categories linked to a common action | 40 | 37 |
| No / partial / complete coverage within the common-action group | 10 / 28 / 2 | 9 / 26 / 2 |
| Papers with a component comparison | 17 | 15 |
| Component comparisons among technical papers with multiple categories | 13 | 12 |
| Papers reporting learner assessment results | 27 | 27 |

Only S031, S055 and S080 leave the original set of 54. All three linked their active inputs to a common action. S031 and S044 account for the two component comparisons removed. The learner comparison in S144 remains.

## Alternative judgments

Each row starts again from the restricted set of 157. Only the listed decisions change. S036 prepares training materials from simulations and S073 advises on proposed exercises. Their exclusion has no additional effect on the multiple-category denominator.

| Change | Papers | Technical papers with multiple active categories | No / partial / complete | All linked |
| --- | ---: | ---: | --- | ---: |
| Exclude SmartTutor S011 as simulation research | 156 | 50 | 17 / 31 / 2 | 36 |
| Also exclude S036 and S073 alongside S011 | 154 | 50 | 17 / 31 / 2 | 36 |
| Admit embedded tutor policies in S031 and S055 | 159 | 53 | 18 / 33 / 2 | 39 |
| Treat the tutor-response audit S080 as instructional assessment | 158 | 52 | 17 / 33 / 2 | 38 |

The narrow distinction between a tutor evaluated in simulation and a benchmark containing a tutor is contestable. BEAGLE compares hint policies in Appendix G, and AgentSchool specifies an adaptive teacher. The retained S011 explicitly varies the policy selecting an instructional action. Across these alternatives the two papers with complete coverage remain S032 and S127. This check addresses scope within the recorded sample. It cannot establish recall of the original searches.

## Historical exclusions and matched cases

- XH010 and S031 both study simulated learners. XH011 and S079 address campus information. Under a broad rule admitting those functions, each excluded member plausibly qualifies on function. Under the restricted rule both members of each pair fall outside. These judgments leave the recorded human uncertainty intact.
- S056 optimizes a graph and U005 annotates resources. Neither specifies a rule applying that product to a particular instructional decision. S111 uses its tags to validate practice items and target feedback. S167 selects the learner's next exercise from performance and other inputs. These last two qualify under both rules.
- XH007 supplies a general skill lookup. The explanation is adapted to its audience, which could count as instruction in a wider definition. Under the restricted rule the application must specify a use in a teaching, practice or assessment task beyond lookup. The service leaves prerequisite checking and activity recommendations to consuming platforms. It therefore falls outside this subset, as do S056 and U005. In S113 the system recommends actions for managing out-of-class work. In S038 it schedules learning sessions from skill gaps. These specific instructional uses qualify.
- XH007 and U005 list the survey authors. The reviewer recorded uncertainty for XH007. Its historical exclusion concerned the route of discovery. The restricted classification is an AI-assisted sensitivity analysis. The initial reviewer judgments are preserved in [the fifth form](decision_review.csv).

Among the 37 papers with all categories linked to a common action in the instructional subset, 13 assessed the action for at least one category. Only S032 assessed it for every active category. The [analysis script](../analysis/check_action_evidence.py) also checks the alternative treatment of S011, S031, S055 and S080.

The 37 papers above use the broad task rule before the input restriction. Requiring prior inputs leaves 35 instructional papers with a common task. Requiring the same agent to use those inputs at a single step leaves 33. Ten tested a decision at that step and two varied a component there. See [the matched results](../data/input_sensitivity.csv).
