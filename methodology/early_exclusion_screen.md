# Provenance of title screening

The archived [title screening file](early_exclusion_screen.csv) contains 457 candidates in priority bands A and B and 703 in C and D. The 94 records removed at the separate metadata stage fall outside this extract. The flags identify candidates for closer examination. The [selection table](../data/selection_flow.csv) reports the consolidated decisions for Figure 1.

## Reproduction

Run `python analysis/check_early_exclusion_screen.py` from the extracted research data package with Python 3.9 or later. It checks all cue fields, title bands, links, queue assignments and record IDs against the distributed metadata. The optional argument `--archive DIR` also compares the seven source fields with the original screening files under DIR. Those files are unnecessary for reproducing the title analysis.

The source fields in `early_exclusion_screen.csv` are candidate ID (R and five-digit rank), priority, year, title, DOI, historical reason and availability of abstract text. A blank historical reason means that the source field was empty (227 records). Abstracts were absent for 518 records. Only titles enter the cue rules. The 207 records dated 2026 require month information to establish coverage through June. Two lack years. The historical year alone places 95 records outside 2019-2026.

Title comparison uses Unicode normalization, case folding and removal of punctuation and spaces. The field `same_title_ids` flags other records with the same normalized title. Ten title groups cover 21 records. R01448 has no usable title characters and is retained under its own ID. Identical titles can represent different versions. Title and DOI matches are links for inspection. No records are merged automatically.

## Procedure

The script records the first matching expression in each cue column. The full terms and word boundaries are in `PATTERNS`. The grounding columns cover resource retrieval, graphs, ontologies, learner information and educational criteria. Broader cues include education, system types such as tutors or agents, and decisions such as recommending activities, adapting content or providing feedback. Generic words such as learning and support deliberately allow weak matches. A single term can match more than one group. For example, tutoring signals both an educational context and a type of system. The lexical fields cannot establish that a mechanism was implemented.

The `title_band` field is calculated for every record before cross-checking the source cases, earlier decisions and years. The `queue` field assigns each record once in the order shown.

| Queue | Records | Interpretation |
|---|---:|---|
| source_case | 6 | R00127, R00128, R00133, R00236, R00238 and R00453 selected separately for source assessment |
| previous_title_recheck | 23 | Earlier title check identified five inclusions, two unavailable sources, one linked version and fifteen screened out |
| existing_paper_match | 2 | R00813 matches S060 and R01055 matches S017 |
| other_selection_match | 0 | Other exact title or DOI match in the selection ledger |
| outside_year_band | 95 | Archived year outside 2019-2026 |
| education_plus_cue | 349 | Education term plus a grounding, system or decision cue |
| mechanism_or_system_only | 176 | Grounding or system cue without an education term |
| other | 509 | Remaining titles without either combination of cues |

The three groups contained 1,034 records after the title check. Their historical values are preserved here. The reassessment ledger provides the subsequent decisions. Previous checks link by ID to `title_recheck.csv`. The two entries there tagged metadata exclusion are outside the 1,160. The match columns link by exact normalized title or DOI to paper IDs, selection report IDs, OpenAlex search keys or coverage search positions, respectively. A vertical bar separates multiple links.

## Missed titles

All six selected cases and the five papers recovered in the earlier title check met the education-plus-cue rule. These examples were known when the rules were written. To examine possible misses, the same expressions were applied to the 168 titles in the detailed subset. Of these, 160 met the first rule and six met only the second. Both rules missed S118 (digital twins) and S122 (mixed-reality authoring). These observations illustrate limitations of title screening. They do not estimate the number of eligible papers among earlier exclusions. The stratified sample also covers titles outside the cue groups.

## Related records

The [abstract signals](abstract_triage.md) guided sampling for the [screening checks](reassessment.md).
