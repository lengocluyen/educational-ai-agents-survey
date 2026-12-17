# Search and paper selection

The survey covers English-language papers published or posted from 1 January 2019 through 30 June 2026. A paper had to describe how an agent used information to select an educational action. Proposed systems qualified if they specified the choice and its inputs. The survey includes learner simulation, services that select information for users and educational graph construction. The [instructional analysis](instructional_scope.md) applies a narrower criterion. Multiple versions of the same work count once.

## Selection of the 233 papers in Figure 1

Figure 1 groups records by their final selection decision. The [selection table](../data/selection_flow.csv) contains one row per report selected for full-text review in the original collection. The [survey dataset](../data/expanded_papers.csv) contains the included papers from both sources.

| Original collection | Count | Basis |
| --- | ---: | --- |
| Records identified | 1,503 | 1,498 database entries and five manual additions in the search summary |
| Records screened | 1,463 | After removing 40 duplicates |
| Screened out or merged | 1,103 | 1,099 records outside the full-text set and four additional links to the same reports |
| Selected for full-text review | 360 | Reports assessed from the text or requiring a text to resolve eligibility |
| No usable full text | 92 | Only partial or bibliographic evidence available for the decision |
| Full texts assessed | 268 | Includes decisions on language and publication date based on a retrieved document |
| Not included after assessment | 55 | 50 exclusions, two linked versions and three unresolved decisions |
| Papers included | 213 | Eligible papers from the original collection |

The two [OpenAlex title searches](openalex_screening.csv) contributed 19 other papers. A known-paper check identified one more. The [survey coding table](../data/survey_coding.csv) covers all 233 papers. The ninth assisted check completed coding for 65 of these papers without changing the selection.

### How to read the selection table

- `report` identifies a candidate. `linked_records` lists the database identifiers. The table links 359 database records to 355 reports. Four papers each have two identifiers. Five entries lack database links. Their correspondence to the five recorded manual additions is uncertain.
- `decision` places the report at its final eligibility stage. The counts come from the available decisions. Individual retrieval attempts are incompletely documented. The 92 cases without usable text include a partial preview (U002). R00008 and R00565 occur in two files and count once each.
- `evidence` identifies the source of the decision. For XH001 to XH004, the [source records](selection_evidence.csv) document extraction from the articles. For XH012 the PDF metadata established the publication year. The [boundary review](selection_boundaries.csv) documents nine other cases. We assigned each record to the stage that determined its eligibility. For example, NR032 was excluded using language metadata even though a reviewer also consulted the original source.
- R00037 and R00360 link to S010 and S035 respectively. Eligibility remained unresolved after reading R00388, R00494 and R00735. All five are outside the survey dataset.

The [screening history](reassessment.md) provides the sampling rules and decision files. The [analysis instructions](../analysis/README.md) explain how to verify and rebuild the table.

### Known paper and publication dates

On 15 December 2026 a known-study check identified [Na Nongkhai and colleagues](https://doi.org/10.1016/j.caeai.2025.100526) outside the two title queries. The [article](https://arxiv.org/pdf/2603.24940) was available online on 4 December 2025 and appeared in the June 2026 issue. Its title and DOI did not match another included paper. In ADVENTURE, the program submission, previous work and concept links guide the selection of the next exercise (pp. 4-6). This educational action qualified the paper as S167.

For the 168 papers with S identifiers, the [source inventory](source_versions.csv) identifies the date, evidence and link used to check eligibility. Figure 2 uses citation_year from the survey dataset for all 233 papers. A source date describes a specific copy. Where the copy gives insufficient detail for the June 2026 cutoff, the inventory records the publication, repository or index evidence used. For S027, S081 and S151 the conference and DOI registration preceded the cutoff. For S098 an indexed record existed in May. The exact publication dates of these four works are uncertain. For R identifiers, use the [screening records](reassessment.md) and [article links](../data/author_coding_65.json).

## Supplementary searches and checks

The searches and checks on 15 December 2026, Paris time, used the same publication window. They focused on educational systems using retrieval or knowledge graphs. The search for graph-based systems allowed retrieval terms without the word *agent*. Other descriptions of educational agents may fall outside these title searches.

### OpenAlex

The [request log](openalex_run.json) gives the two executed requests, times, publication filters, fields, response counts and sorting order. Execution was at 23:12 UTC on 14 December, corresponding to 00:12 in Paris on 15 December. Both requests used the OpenAlex Works endpoint, the title search field, ascending publication date and a page size of 100. Query 1 returned 22 rows and query 2 returned 58. All results for each query fit on the first page.

**Query 1**

~~~text
("knowledge graph" OR "GraphRAG" OR "graph RAG") AND ("retrieval" OR "RAG" OR "agentic" OR "agent" OR "agents") AND ("educational" OR "tutoring" OR "course" OR "classroom" OR "tutor" OR "teaching" OR "education")
~~~

**Query 2**

~~~text
("RAG" OR "retrieval augmented" OR "retrieval-augmented") AND ("tutor" OR "tutoring" OR "educational" OR "education" OR "course" OR "grading" OR "assessment" OR "teaching") AND ("agentic" OR "agent" OR "agents")
~~~

The [OpenAlex screening file](openalex_screening.csv) preserves all 80 result positions. Records were matched first by lowercase DOI, or by OpenAlex identifier when no DOI was recorded. OA011 and OA012 each appeared in both queries, leaving 78 records. Publication and source checks linked two additional formats to other records. The following counts are mutually exclusive.

| Decision on OpenAlex records | Count |
| --- | ---: |
| Previously included papers | 7 |
| Papers also included from the title check | 2 |
| Paper recovered from the unavailable records | 1 |
| Further inclusions | 19 |
| Additional publication or presentation of a listed work | 2 |
| Outside the scope, language or document type | 24 |
| Full text unavailable | 23 |

OA003 is a second record of S015. OA049 is a video associated with the student abstract OA054. OA011 also arose in a check of a known title. OA026 links the conference paper to the accessible preprint used for S166. OA050 links NR023 to the version of S143 deposited in Zenodo. OA074 and S157 refer to the same deposit. The OpenAlex record gives the repository title, while the paper list uses the title on the PDF. The similar titles of OA038 and OA045 suggest a possible relationship. Both remained unavailable, so their identities were kept separate.

## Provenance of title, retrieval and eligibility checks

The [title decisions](title_recheck.csv) cover the matches from applying the following case-insensitive regular expression to titles in the two groups of archived screening exclusions.

~~~text
\brag\b|retrieval[\W_]*augment|graph[\W_]*rag|knowledge[\W_]*graph
~~~

Of 1,160 records excluded at initial screening, 23 matched. Five papers met the criteria, 15 titles were outside scope, and two full texts could not be obtained. One further match, R00720, was the short conference version of S020. The [full manuscript](https://arxiv.org/abs/2604.03926) describes that relationship. Of the 94 records excluded on metadata, two additional titles matched. Both had IEEE abstracts and no accessible full text. These checks cover only titles matching the expression.

### Retrieval and eligibility checks

We followed DOI links, OpenAlex locations and publisher and repository links. A landing page alone did not establish full-text access. Of the 41 initial missing texts, we recovered 16, included nine and excluded seven. Language metadata ruled out NR032. The other 24 remained unavailable.

Four publisher articles were available in saved HTML. NR027 (S168) and NR033 (S169) met the criteria. NR036 is a narrative review. NR037 describes a predictive system without specifying how a prediction leads to a tutoring action. The reviewer referred NR037 and S165 (NR021) to the authors. In S165 the lecturer selected the questions and course changes. Neither paper specified how the agent selected the next educational action. Both were excluded. The identifiers preserve links to the original decisions.

Four of the five uncertain records had sufficient text for a decision. U001 specifies how the system selects controls for educational content and is included as S162. U003 omits the decision mechanism, U004 uses fixed feedback scripts, and U005 specifies offline tagging without an educational action. U002 remained unavailable beyond a partial preview. S111 met the action criterion because the tags informed the validation of exercises for practice and feedback after errors (p. 7).

### Educational actions and supporting services

The [boundary review](selection_boundaries.csv) reexamines the sources of three late additions and six exclusions with no specific criterion on file. The original decision and the interpretation of the available source are separate fields. XH007 returns explanations in response to a skill query. XH010 simulates pharmacy students and XH011 selects campus information. Their scope overlaps with S031 or S079. The reviewer examined all three papers and judged eligibility uncertain. Figure 1 retains the three exclusion decisions. The reviewer's uncertainty concerns the interpretation of scope. The reviewer retained S056 as an example of educational infrastructure. The [fifth form](decision_review.csv) records these four judgments. The other six entries in the boundary review were outside this exercise. A later interpretation does not establish an original exclusion reason.

The earlier [instructional analysis](instructional_scope.md) applies a single use criterion to the 168 papers with S identifiers and four comparable outside records. The restricted set retains 157 papers. It excludes general skill lookup without a specified teaching task, simulation research, institutional information and infrastructure without a specified instructional use. The [row-level decisions](instructional_scope.csv) keep historical membership separate from this analytical restriction.

## Separate search for learner comparisons

The [three additional searches](coverage_queries.json) and [38 positions](coverage_screen.csv) concern adaptive decisions in tutoring. None of the queries required agent terminology. The records give the order of the results, sources, evidence available and screening reasons. The check sought a change of instructional policy within a tutor and an assessed result for learners. It was designed to find informative examples of these comparisons. It cannot provide an estimate of their prevalence.

A03 (Koike), A08 (Tithi) and B05 (Katz, Rimac) met these conditions. A05 and A11 remain unresolved on the records available. Three known papers were examined separately, of which Tithi was also A08. The other two were Yannier and colleagues on adaptive task selection and the LearnLM trial of supervised tutoring. The latter was selected for its transfer measure and compared two complete arrangements. The [five distinct papers](external_cases.csv) form the additional synthesis in Section 4.7. The field single_module_comparison indicates whether the study compared policies for one named instructional function. Several operations can change within a policy. The measure does not imply a single parameter change.

A reviewer checked the original texts and classifications of these five papers with AI assistance. The other results, including A05 and A11, were outside this check. All five comparisons are separate from Figure 1.

## Provenance of the 168 papers with S identifiers

The [selection file](selection_records.csv) for the [S papers](../data/papers.csv) has 254 linked entries. It contains 205 identifiable entries from the archived summary and 49 others. Across both sources it lists 168 inclusions, 37 exclusions or removals and 49 records without usable text. The 37 comprise 26 earlier decisions, ten other full-text exclusions and one language exclusion. The 95 follow-up entries account for 35 of the inclusions, 11 of the exclusions and all 49 unavailable sources. The [review worksheet](author_review.csv) also covers S111, 39 preliminary exclusions and ten record links.

The 49 unavailable records comprise 24 from the retrieval check, one partial preview, four from the two checks of excluded titles and 20 further OpenAlex records. Of 23 unavailable OpenAlex results, three also appear under other routes (NR005, R00062 and R00692). Source-specific counts can therefore overlap.

- `report_id` is the current identifier. The S identifiers match those in the earlier paper list. The 65 papers in the reassessment ledgers use their R identifiers. S165 remains only in the decision history. The fields beginning with `archived_` preserve the 205 earlier entries, including the identifiers of papers later recovered. The earlier reason is shown when it differs from the current reason.
- `selection_route` identifies where the current decision was made. `database_candidate_ids` and `openalex_keys` list linked identifiers separated by a vertical bar. The title check records the separate link between R00720 and S020.
- `selection_doi` preserves the identifier used in selection. The paper list gives the version cited in the survey. `access_reference` links to the available source or access route where recorded.
- `access_observations` gives recorded server responses during retrieval checks. These are partial logs. A failed request may precede successful access via another route. The retrieval field records the final outcome.
- The [OpenAlex screening file](openalex_screening.csv) retains indexed metadata. `query_positions` links each record to its one-based result positions. For example, Q1.11 and Q2.16 refer to the same record. Decisions use the publication itself when the index differs, as for the language of OA013.

## Initial search records and provenance of the aggregate counts

The table preserves the original aggregate summary for provenance. Figure 1 uses the linked decisions above for screening and eligibility. The available search records lack the complete source-specific queries, execution dates, result limits, ordering and pagination.

| Step | Count | Basis |
| --- | ---: | --- |
| Export entries | 1,498 | 1,147 combined entries and 351 Scopus entries |
| Database candidates | 1,458 | After matching DOIs and normalized titles across exports |
| Records screened | 1,463 | Database candidates and five recorded manual additions |
| Screening exclusions | 1,254 | 1,160 initial exclusions and 94 exclusions after checking metadata |
| Papers sought | 209 | Aggregate count |
| Unavailable | 41 | 25 could not be located and 16 had access or retrieval errors |
| Papers assessed | 168 | Aggregate count |
| Full-text exclusions | 30 | Aggregate count |
| Unresolved at that stage | 5 | Four articles and one preview |
| Initially included | 133 | S001–S133 |

The combined export identified Semantic Scholar in 508 entries, OpenAlex in 401, Crossref in 237 and HAL in 20. An entry could identify several sources. The database hit totals are unknown. Screening prioritized candidate titles and abstracts by relevance. Bands A and B comprised 741 candidates and bands C and D comprised 717.

The 205 identifiable entries comprise 133 inclusions, 26 exclusions or removals, five uncertain cases and 41 unavailable records. The 209 sought, 168 assessed and 30 excluded in the summary cannot all be traced to individual records. The 168 assessed papers in this summary differ in composition from the 168 included papers with S identifiers.

- Of the 1,458 database records, 294 advanced and four were uncertain. Removing 94 on metadata grounds left 204 links to 200 papers. S018, S073, S090 and S113 each link to two database records. XH002 was matched using a title alias. The timing of version matching is unknown.
- The five entries without a database match are XH005 to XH007, added manually, and S122 and U005, whose routes are uncertain.
- The 26 exclusions or removals consist of X001 to X012, 12 earlier exclusions and two earlier removals. Six earlier entries lack a specific reason. A download record alone cannot establish full-text assessment.

## Initial search expressions

The Boolean expressions summarize the search concepts. The variants are the shorter query labels recorded in export metadata. They do not reconstruct exact source-specific syntax.

### Broad educational AI agents

```text
("AI agent" OR "LLM agent" OR "autonomous agent" OR
"multi-agent system" OR "pedagogical agent" OR "educational agent")
AND
("education" OR "learning" OR "teaching" OR "tutoring" OR
"learning analytics" OR "intelligent tutoring system")
```

- `"AI agent" education`
- `"LLM agent" education`
- `"autonomous agent" education`
- `"multi-agent system" education`
- `"pedagogical agent" education`
- `"educational agent" tutoring`
- `"intelligent tutoring system" agent`

### Knowledge grounding

```text
("AI agent" OR "LLM agent" OR "autonomous agent" OR
"multi-agent system" OR "pedagogical agent" OR "educational agent")
AND
("education" OR "learning" OR "teaching" OR "tutoring" OR
"learning analytics" OR "intelligent tutoring system")
AND
("knowledge graph" OR ontology OR "knowledge base" OR
"learner model" OR competency OR "skill graph" OR prerequisite OR
"structured knowledge" OR "semantic web")
```

- `"AI agent" education "knowledge graph"`
- `"LLM agent" tutoring ontology`
- `"educational agent" "knowledge base"`
- `"pedagogical agent" "learner model"`
- `"intelligent tutoring system" competency`
- `"educational agent" prerequisite`
- `"AI agent" education "semantic web"`
- `"AI agent" education "structured knowledge"`

### Pedagogical evaluation

```text
("AI agent" OR "LLM agent" OR "autonomous agent" OR
"multi-agent system" OR "pedagogical agent" OR "educational agent")
AND
("education" OR "learning" OR "teaching" OR "tutoring" OR
"intelligent tutoring system")
AND
("evaluation" OR "learning outcome" OR "learning gain" OR
"pedagogical evaluation" OR "educational effectiveness" OR
"feedback quality" OR "assessment validity" OR "usability" OR
"engagement" OR "trust" OR "fairness" OR "privacy" OR "safety")
```

- `"AI agent" education evaluation`
- `"LLM agent" tutoring "learning outcome"`
- `"LLM agent" education "learning gain"`
- `"pedagogical agent" "feedback quality"`
- `"educational agent" "assessment validity"`
- `"intelligent tutoring system" usability trust`
- `"AI agent" education fairness privacy safety`
- `"educational agent" engagement trust`
