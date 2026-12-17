# Provenance of abstract screening

The first title check left 1,034 candidate records in three queues. The archived metadata contain abstract text for 609 and no abstract for 425. Abstracts were available for 178 of the 349 records with an education term and another cue, 112 of the 176 with a mechanism or system term alone, and 319 of the remaining 509. The six cases selected separately for source assessment are outside these queues.

The CSV contains candidate IDs and flags. Join on candidate_id in early_exclusion_screen.csv for the title, year, DOI and original priority. A value of 1 indicates that the expression occurred in the archived abstract. A value of 0 indicates that it did not occur. Blank values identify records with no archived abstract. The same expressions apply to every available abstract, irrespective of title group.

The program divides the abstract at sentence punctuation, semicolons and line breaks. It searches for education, system and action terms, terms for five possible sources of grounding, and review expressions. The five groups cover retrieval, graphs, ontologies, learner information and educational criteria. The same_sentence flag indicates an action term and a grounding term in the same segment. The education and system terms may occur elsewhere in the abstract. The full expressions are in analysis/check_abstract_triage.py.

| Priority group | Records | Rule |
|---|---:|---|
| same_sentence | 65 | Education, system and action terms with action and grounding in the same segment, no review term |
| across_sentences | 44 | Same terms in the abstract, action and grounding in separate segments, no review term |
| review_terms | 26 | All four types of terms plus a review expression |
| context_only | 79 | Education, system and action terms without a grounding term |
| other | 395 | At least one of the three education, system or action terms absent |
| missing | 425 | No archived abstract |

Of the 65 first-priority records, 36 were in the first title group, seven in the second and 22 outside both. These groups indicate reading priorities. A co-occurrence can refer to an objective, a related system or a different task. Generic terms such as skills and generation also occur in unrelated work. Records can describe the same study in different publication versions. The flags establish neither eligibility nor a count of distinct studies.

## Examples for source assessment

These questions guided assessment of the archived abstracts. The [early ledger](screening_reassessment.csv) records the source used and the decision for each example.

| Candidate | Question for the full text |
|---|---|
| R00071 | Does the sequencing policy select a learner activity from the estimated knowledge state, and how was the selection tested? |
| R00183 | Which mathematics errors trigger particular feedback or guidance? |
| R00360 | How does an error trigger an intervention, and does repeating that intervention change subsequent performance? |
| R00504 | Does detected inattention trigger a specific tutoring response, and how are attention and learning assessed separately? |
| R00511 | Do recorded difficulties determine which practice task or video the tutor recommends? |
| R01223 and R01244 | Do these two versions describe the same participants and feedback coach? Their abstracts share the opening account of the intervention. |

Run `python analysis/check_abstract_triage.py` from the extracted package to recalculate priority groups and check the candidate IDs and missing values. Add `--archive DIR` to recreate the flags from the original screening files under DIR. The distributed records omit abstract text. Checking the extraction of signals requires the original archive.

## Related records

See the [sampling procedure](reassessment.md) for the subsequent decisions and the [selection table](../data/selection_flow.csv) for Figure 1.
