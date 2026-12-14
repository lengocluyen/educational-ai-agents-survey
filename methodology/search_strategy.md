# Search and paper selection

The survey covers English-language research papers published or posted from 1 January 2019 through 30 June 2026. A paper had to describe a system that selects an educational action. Examples include selecting evidence for an answer, choosing feedback and deciding which activity to recommend. A proposed system qualifies when it specifies how information guides the action. Offline analysis alone does not qualify. The unit is a paper. Multiple versions of the same work count once.

## How the 166 papers were identified

| Source of first inclusion | Included | Records |
| --- | ---: | --- |
| Papers in the initial synthesis | 133 | S001–S133 |
| Full texts recovered from the 41 unavailable records | 8 | S143, S158–S161, S163–S165 |
| Eligibility decisions on five uncertain cases | 1 | S162 |
| Targeted review of titles excluded during screening | 5 | S134, S136–S139 |
| Additional papers located by the OpenAlex title searches | 19 | S135, S140–S142, S144–S157, S166 |

These routes are mutually exclusive. When more than one search identified a paper, the table gives priority to the initial selection, retrieval checks and title checks, in that order. The [selection records](selection_records.csv) link each included identifier to the [paper list](../data/papers.csv). All supplementary screening decisions are AI-assisted and await author checking.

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

### Check of excluded titles

The [title decisions](title_recheck.csv) cover the matches from applying the following case-insensitive regular expression to titles in the two groups of excluded candidates.

~~~text
\brag\b|retrieval[\W_]*augment|graph[\W_]*rag|knowledge[\W_]*graph
~~~

Of 1,160 records excluded at initial screening, 23 matched. Five papers met the criteria, 15 titles were outside scope, and two full texts could not be obtained. One further match, R00720, was the short conference version of S020. The [full manuscript](https://arxiv.org/abs/2604.03926) describes that relationship. Of the 94 records excluded on metadata, two additional titles matched. Both had IEEE abstracts and no accessible full text. These checks cover only titles matching the expression.

### Retrieval and eligibility checks

Retrieval used available DOI links, OpenAlex locations and targeted searches of publisher sites and repositories. A working landing page did not by itself establish access to a complete paper. Among the 41 unavailable records, 12 full texts were recovered. Eight met the criteria and four were excluded after full-text assessment. One further paper, NR032, was excluded on language metadata. The other 28 remained unavailable.

Four of the five uncertain records had sufficient text for a decision. U001 specifies how the system selects controls for educational content and is included as S162. U003 omits the decision mechanism, U004 uses fixed feedback scripts, and U005 specifies offline tagging without an educational action. U002 remained unavailable beyond a partial preview.

## How to read the records

The selection file has 253 linked records across the searches. It includes the 205 identifiable entries in the initial selection file and 48 additional entries requiring a full text or an eligibility decision. Preliminary title and publication-type exclusions from supplementary searches remain in their corresponding screening files. These 253 records cover 166 inclusions, 34 exclusions or removals at different stages, and 53 records without usable full text. The 34 comprise 26 earlier decisions, seven additional full-text exclusions and one language exclusion.

The 53 unavailable records comprise 28 from the retrieval check, one partial preview, four from the two checks of excluded titles and 20 further OpenAlex records. Of 23 unavailable OpenAlex results, three also appear under other routes (NR005, R00062 and R00692). Each is counted once. The number of distinct studies represented by unavailable records is unknown.

- `report_id` is the current identifier. S identifiers match the included paper list. The fields beginning with `archived_` preserve the 205 earlier entries, including the identifiers of papers later recovered. The earlier reason is shown when it differs from the current reason.
- `selection_route` identifies where the current decision was made. `database_candidate_ids` and `openalex_keys` list linked identifiers separated by a vertical bar. The title check records the separate link between R00720 and S020.
- `selection_doi` preserves the identifier used in selection. The paper list gives the version cited in the survey. `access_reference` links to the available source or access route where recorded.
- `access_observations` gives recorded server responses during retrieval checks. These are partial logs. A failed request may precede successful access via another route. The retrieval field records the final outcome.
- The [OpenAlex screening file](openalex_screening.csv) retains indexed metadata. `query_positions` links each record to its one-based result positions. For example, Q1.11 and Q2.16 refer to the same record. Decisions use the publication itself when the index differs, as for the language of OA013.

## Initial search records

The original searches covered educational agents, knowledge grounding and evaluation. The available records do not establish the full sequence of source-specific queries, execution dates, result limits, sorting order or pagination. The counts below describe the archived selection summary before the supplementary checks.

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

The 205 identifiable entries comprise 133 inclusions, 26 exclusions or removals, five uncertain cases and 41 unavailable records. The archived totals of 209 sought, 168 assessed and 30 excluded cannot all be linked to individual papers. In particular, the four-record numerical difference cannot establish which papers underwent a full-text assessment.

- Of 1,458 database records, 294 advanced and four were uncertain. Removing 94 on metadata grounds left 204 links to 200 papers. S018, S073, S090 and S113 each link to two database records. XH002 was matched using a title alias. The timing of the version matching is unknown.
- The five papers without a database match include three late manual additions (XH005–XH007) and two papers with unconfirmed discovery routes (S122 and U005). The records do not establish their correspondence to the five manual additions in the aggregate summary.
- The 26 exclusions or removals consist of X001–X012, 12 earlier exclusions and two earlier removals. Six earlier entries lack a specific reason. A download record alone cannot establish full-text assessment.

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
