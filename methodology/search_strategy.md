# Search and paper selection

The review covers English-language papers from 1 January 2019 through 30 June 2026. Its three search families focus on educational agents, knowledge grounding and evaluation. The available expressions and query variants appear below. The records do not establish the complete query sequence for each database, execution dates, result limits, sorting order or pagination.

## Recorded counts

| Step | Count | Basis |
| --- | ---: | --- |
| Export entries | 1,498 | 1,147 combined entries and 351 Scopus entries |
| Database candidates | 1,458 | After matching DOIs and normalized titles across exports |
| Records screened | 1,463 | Database candidates plus five recorded manual additions |
| Screening exclusions | 1,254 | 1,160 initial exclusions plus 94 exclusions after checking metadata |
| Papers sought | 209 | 1,463 less 1,254 |
| Unavailable | 41 | 25 could not be located and 16 had access or retrieval errors |
| Papers assessed | 168 | 209 less 41 |
| Recorded full-text exclusions | 30 | Aggregate selection summary |
| Unresolved | 5 | Outside the synthesis |
| Included | 133 | S001–S133 |

The combined export identified Semantic Scholar in 508 entries, OpenAlex in 401, Crossref in 237 and HAL in 20. A single entry could identify several sources. These counts describe the saved exports. Total database hits are unknown. The search used title and abstract relevance to prioritize the database candidates. Bands A and B comprised 741 candidates and bands C and D comprised 717.

## Linking selection decisions to papers

The [selection table](selection_records.csv) identifies 205 distinct papers. The entries cover 133 inclusions, 26 exclusions or removals, five unresolved cases and 41 unavailable papers. The identities underlying the historical totals of 209 sought, 168 assessed and 30 excluded could not be fully reconciled. The 205 rows must not be used as a replacement for any of those totals.

- `report_id` identifies each paper. The S identifiers match the included papers in the review. X marks 12 exclusions, XH marks 12 earlier exclusions and two earlier removals, U marks unresolved cases and NR marks unavailable papers. Six XH entries lack a specific criterion. Their reasons remain unknown.
- `identification` describes the available link to the search. Of 200 papers linked to database candidates, XH002 was matched using a title alias. Three late manual additions (XH005–XH007) were excluded. The route for S122 and U005 remains unconfirmed. The five papers without a database match cannot be assumed to be the original five manual additions.
- `database_candidate_ids` lists the database records remaining after screening and metadata exclusions. Of the 1,458 candidates, 294 initially advanced and four were uncertain. Removing 94 on metadata grounds left 204. Four papers (S018, S073, S090 and S113) each link to two versions, separated by a vertical bar. These 204 links therefore identify 200 distinct papers. Matching versions does not establish when they were combined.
- `retrieval` records available evidence of access. A download record alone cannot establish that the full paper was assessed. Only a preview was available for U002. The other four unresolved cases had article text. For unavailable papers, `reason` summarizes the access issue. Complete attempt histories and author contacts are unknown.
- `selection_doi` preserves the DOI recorded during selection if available. The version cited in the review may differ. Use `report_id` to match included papers with their cited versions.

## Search expressions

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
