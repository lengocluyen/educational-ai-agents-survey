# Search, screening and eligibility

The survey covers English-language papers published or posted from 1 January 2019 through 30 June 2026. A paper had to describe how an agent used information to select an educational action. A proposed system qualified if it specified the choice and its inputs. This rule includes tutoring, assessment, learner simulation and educational services with a specified decision. A prediction, static interface or offline tagging process alone was insufficient. The survey excluded retracted articles.

We matched publication versions by title, authors, system, tasks and participants. An extension that reanalysed the same participants, tasks and outcomes counted once. Separate papers on one system could qualify when the tasks, designs or evidence differed. These papers may share participants. The [survey data](../data/survey_coding.csv) give the cited year for Figure 2 and a link to the source used for coding. When an exact public availability date was uncertain, screening used conference dates for S027, S081 and S151. We used indexing evidence for S098 (May 2026) and R00688 (April 2026).

## Figure 1

The [screening records](screening.csv) contain one row per database record after deduplication and one row for each of five reports without a database link. The [report index](../data/selection_flow.csv) groups these records by report for the full-text stages. The [OpenAlex record list](openalex_screening.csv) identifies overlaps between the two search routes. Each included paper appears once in the survey data.

| Stage | Original collection | Supplementary sources |
| --- | --- | --- |
| Identification | 1,498 database entries and five recorded manual additions | 78 distinct OpenAlex records from two title searches |
| Screening | 1,463 records after removal of 40 duplicates | 24 outside scope and two linked versions |
| Selected for full-text review | 393 reports after screening out 1,065 records and merging five links | 52 reports |
| Assessed for eligibility | 284 reports, with 109 lacking usable full text | 29 reports, with 23 unavailable |
| Included | 222 papers after 55 exclusions, two linked versions and five unresolved decisions | 19 papers after accounting for ten overlaps, plus one known paper |

The two routes contributed **242 papers**. Three unavailable reports (NR005, R00062 and R00692) also appear in the OpenAlex list. Unavailable totals are specific to each route.

Run `python analysis/reconcile.py` from the package root to check the record links, decisions, sampling strata, query positions, omission flags and included identifiers. The `--write` option rebuilds the report index from the screening records.

## Evidence for selection

The original collection combined an export of 1,147 records with 351 Scopus entries. The combined export identified Semantic Scholar in 508 entries, OpenAlex in 401, Crossref in 237 and HAL in 20. An entry could identify several sources. Complete source-specific queries, execution dates, database hit totals, limits, sorting and pagination were unavailable for these exports. The search expressions below preserve the concepts and recorded query variants.

The 1,458 database records have identifiers R00001 to R01458. Among the selected reports, 393 database records refer to 388 reports. R00059, S018, S073, S090 and S113 each have two links. XH002 was matched using a title variant. No database link was established for S122, U005 or XH005 to XH007. The search summary records five manual additions, but their identities cannot be inferred from this numerical match.

- `record` identifies the screening entry. `report` links to the report index and, for included papers, to `study_id`. The identifiers of unlinked reports serve as both keys. A `merged` row supplies an additional link to an existing report.
- `decision` records the disposition used in Figure 1. `reason` and `evidence_basis` describe the decision, and `source_reference`, `source_location`, `source_sha256` and `access_evidence` identify available evidence. A blank entry means the information was unavailable or inapplicable. For X006 the record gives the title and exclusion reason, but no source link or file checksum. The `reference_id` and `related_record` columns preserve cross-references.
- `screening_reason` preserves an earlier screening label when it differs from the final reason. `eligibility_evidence` and `uncertainty` retain qualifications. Six exclusion or removal records (XH008 to XH011, XH013 and XH014) lack a specific original reason. XH007, XH010 and XH011 remain excluded, although a reviewer judged their educational scope uncertain. The notes on the available sources do not establish the original exclusion reasons.

We followed available DOI, publisher, repository and OpenAlex links. Individual retrieval attempts were incompletely recorded. The 109 reports without usable full text include a partial preview (U002). R00008 and R00565 each have one entry despite multiple checks. NR032 was excluded using language metadata. Of the assessed reports, R00037 and R00360 were linked to S010 and S035. The available texts of R00367, R00388, R00494, R00735 and R01054 left the role of the agent in selecting educational support unresolved.

## Screening priorities and sensitivity analyses

We prioritized titles and abstracts using terms for educational contexts, agents, adaptation and evaluation. The case-insensitive title expression for retrieval and graph systems was `\brag\b|retrieval[\W_]*augment|graph[\W_]*rag|knowledge[\W_]*graph`. The screening file records the route used for each decision. We examined all 65 records where relevant cues appeared together in one sentence and sampled ten records in each of seven other abstract or missing-abstract groups. Within each group, records were ordered by the hexadecimal SHA-256 digest of the UTF-8 string `KAIS-AGE-2026-12-16|` followed immediately by the database identifier. The first ten were selected. Six other records were examined directly.

For the remaining 899 prioritized records, `review_priority` and `priority_basis` describe the indications of adaptive support. We examined 24 for adaptive support. The [focused screen](focused_screening.csv) covers all 47 remaining priority B records with only title evidence. The other 828 retained their decisions. These checks do not estimate the number of eligible studies in the remaining records.

An author checked the 11 proposed inclusions against full texts. The author confirmed nine inclusions and excluded two. The other 36 records retain the AI-assisted screening decisions. The author checked and accepted the proposed codes for all nine papers, six in the worksheet and three in a subsequent source check (R00376, R00418 and R00987). In the focused screen, author_evidence and author_decision record the author's assessment after clarification. No author response is inferred from an empty field. The focused screen gives the original labels, source evidence, dates and current decisions. R00688 has April 2026 indexing evidence and an October issue. R00847 has a May 2026 index record and a September issue. Its introduction alone was available, so it remains outside the survey.

R00100 duplicates R00059 despite a letter/digit difference in the DOI. R00549 is correspondence about S085. Thirteen records were screened out using abstracts or publication details. We sought the remaining 33 full texts. Seventeen were unavailable or incomplete. Among 16 assessed papers, nine were included, five were excluded and two remained unresolved. R00367 leaves the allocation of instructional choices between teacher and tutor unclear. R01054 estimates learner motivation but gives insufficient information on which feedback the estimate selects.

The author excluded R01216 after reading the full article because the design left the selection of a particular activity insufficiently specified. The initial worksheet recorded a preview. The author subsequently confirmed full-text review. R00693 qualifies because the agent selects portfolio evidence and uses it to assess performance against rubric criteria.

The author classified R00566 as a neural-network assessment paper and retained the exclusion. Its policy selects the next question using a proficiency estimate. This is an exception to the functional rule. Counting it increases the number of specified common decisions from 49 to 50, those with a linked test from 15 to 16 and component comparisons from four to five. The [alternative codes](eligibility_sensitivity.csv) are AI-assisted and apply only to this sensitivity analysis. The file also records R01216 as a design-only alternative. Neither paper is counted in the 242 survey papers. R01002, R00689 and R00829 remain without a usable full text. Their abstracts identify adaptive music learning, a two-agent nursing simulation and tailored patient education respectively. The abstracts leave the operative selection rules unclear.

The omission analyses each start from the complete survey. `omit_targeted=yes` identifies five included title matches and the 19 OpenAlex additions, leaving 218 papers. `omit_two_groups=yes` identifies 15 inclusions from the bibliographic screen and 14 from the adaptive support check, leaving 213. An additional check in the analysis files omits the three papers whose codes the author confirmed separately. It leaves 239 papers, 15 of 48 with a test at the selected decision and four component comparisons. Omitting all nine focused inclusions leaves 233.

## Additional sources

On 15 December 2026, Paris time, two OpenAlex title queries targeted retrieval and knowledge graphs within the same publication window. The [request log](openalex_run.json) records the exact expressions, filters, execution times and pagination. Both requests used ascending publication date and a page size of 100. The first returned 22 positions and the second 58. Each result set fit on one page. We matched records by lowercase DOI, or by OpenAlex identifier when no DOI was recorded. OA011 and OA012 each appeared twice. The `query_positions` field links the 78 distinct records to all 80 positions.

On 15 December 2026 a known-study check identified [Na Nongkhai and colleagues](https://doi.org/10.1016/j.caeai.2025.100526) outside the two title queries. The [article](https://arxiv.org/pdf/2603.24940) was available online on 4 December 2025 and appeared in the June 2026 issue. Its title and DOI did not match another included paper. In ADVENTURE, the program submission, previous work and concept links guide the selection of the next exercise (pp. 4-6). This educational action qualified the paper as S167.

## Separate instructional comparisons

The [three searches](coverage_queries.json) and [38 result positions](coverage_screen.csv) concerned changes in instructional support within a tutor and measured learner outcomes. They allowed studies without agent terminology. The [five comparison studies](external_cases.csv) include three search matches and two other known papers. They met the functional and date requirements. The ADVENTURE check concerned a known system irrespective of its evaluation. The five instructional cases were selected specifically for a comparison and a measured learner outcome. We kept this outcome-selected set separate when estimating frequencies. We found no matches by title, DOI or source checksum to the survey papers. This check cannot establish participant independence. Counting all five as additional papers with scores gives 7 of 66 under the component rule and 16 of 66 under the policy rule. These calculations do not add cases to the 49 shared decisions.

## Search expressions for the original collection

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
