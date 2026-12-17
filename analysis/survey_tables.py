"""Reproduce the 233-paper analytical tables from the two sets of source coding."""
import argparse
from collections import Counter
from dataset import DATA, FEATURES, MECHANISMS, Survey, indexed, read_csv, write_csv


def checked_tables(folder):
    d = Survey(folder, full=True)
    records = indexed(read_csv(folder / 'expanded_papers.csv'), 'survey', 'record', d.ids)
    rows, tests = [], []
    for i, paper in sorted(records.items()):
        r, a = d.review[i], d.context[i]
        for col, levels in [('active', (4, 5)), ('tested', (5,))]:
            mask = {c for c, m in zip('RGOLC', MECHANISMS) if d.levels[i][m] in levels}
            if mask != set(paper[col].split('|')) - {'-'}:
                raise ValueError(f'{i} has conflicting {col} and grounding levels')
        for col, values in [('technical', d.technical), ('learner', d.outcome['human_learning'])]:
            if (i in values) != (paper[col] == 'yes'):
                raise ValueError(f'{i} has conflicting {col} labels')
        if not d.purposes[i]['purpose_groups']:
            raise ValueError('Missing purpose for ' + i)
        fields = (*FEATURES, 'learner_state_origin', 'facing', 'educational_level', 'assessment_setting')
        row = dict(study_id=i, citation=paper['citation'], title=paper['title'],
                   citation_year=paper['citation_year'], doi=d.papers[i]['doi'],
                   implementation_status=a['implementation_status'],
                   **{k: a[k]['value'] for k in fields},
                   purpose_groups='|'.join(d.purposes[i]['purpose_groups']),
                   design=r['design'], outcomes='|'.join(r['outcome_type']),
                   criterion_type=d.audit[i]['criterion_type'],
                   **{f'level_{m}': ('U' if d.levels[i][m] is None else d.levels[i][m])
                      for m in MECHANISMS},
                   **{k: paper[k] for k in ('technical', 'active', 'tested', 'common', 'action_tests',
                                             'action_comparisons', 'learner', 'delayed', 'learner_comparison')},
                   source_location=a['source_pages_checked'], assessment_finding=r['assessment_findings'],
                   findings=r['outcomes_and_findings'])
        rows.append(row)
        for c, m in zip('RGOLC', MECHANISMS):
            if i not in d.technical or i not in d.operational[m]:
                continue
            tests.append(dict(study_id=i, mechanism=m, level=d.levels[i][m],
                              test_type=d.tests[i, m], common_decision=paper['common'],
                              tested_at_decision='yes' if c in paper['action_tests'] else 'no',
                              component_at_decision='yes' if c in paper['action_comparisons'] else 'no'))
    if len(d.ids) != 233 or len(set(r['outcome_id'] for r in d.conditions)) != len(d.conditions):
        raise ValueError('Check survey and assessment IDs')
    if ({r['study_id'] for r in d.reported if r['timing_category'] == 'delayed'}
            != {s for s, r in records.items() if r['delayed'] == 'yes'}):
        raise ValueError('Delayed assessments disagree with the screening data')
    multi = {s for s in d.technical if sum(s in g for g in d.operational.values()) >= 2}
    architecture = []
    for status in sorted({d.context[s]['multi_agent_coordination']['value'] for s in multi}):
        eligible = [records[s] for s in multi if d.context[s]['multi_agent_coordination']['value'] == status]
        common = [r for r in eligible if r['common'] == 'yes']
        architecture.append(dict(coordination=status, multi=len(eligible), shared=len(common),
                                 tested=sum(r['action_tests'] != '-' for r in common),
                                 varied=sum(r['action_comparisons'] != '-' for r in common),
                                 untraced=len(eligible)-len(common)))
    sensitivity = []
    def coverage(rule, pool, kinds, combine=False):
        counts = Counter()
        for s in pool:
            used, tested = set(), set()
            for m in MECHANISMS:
                if s not in d.operational[m]:
                    continue
                key = 'graph_or_ontology' if combine and m in ('knowledge_graph', 'ontology_semantic_web') else m
                used.add(key)
                if d.tests[s, m] in kinds:
                    tested.add(key)
            if len(used) >= 2:
                counts['all' if used == tested else 'some' if tested else 'none'] += 1
        sensitivity.append(dict(rule=rule, papers=sum(counts.values()), none=counts['none'],
                                some=counts['some'], all=counts['all']))
    all_types = {'representation', 'output', 'fidelity', 'comparison'}
    coverage('any_direct_test', multi, all_types)
    coverage('exclude_representation_only', multi, all_types - {'representation'})
    coverage('component_comparison', multi, {'comparison'})
    coverage('omit_uncertain_grounding', {s for s in multi if None not in d.levels[s].values()}, all_types)
    coverage('merge_graph_and_ontology', multi, all_types, True)
    headline = next(r for r in read_csv(folder / 'expanded_counts.csv') if r['sample'] == 'full')
    for field in ('none', 'some', 'all'):
        key = dict(none='none_anywhere', some='partial_anywhere', all='complete_anywhere')[field]
        if sensitivity[0][field] != int(headline[key]):
            raise ValueError(f'Check the {field} coverage count')
    if sum(r['tested'] for r in architecture) != int(headline['on_decision']):
        raise ValueError('Check the decision linkage')
    fields = ('outcome_id', 'study_id', 'outcome_family', 'condition', 'result_reported',
              'ai_availability', 'scoring_agent', 'timing_category', 'transfer_administration',
              'transfer_result_reported', 'source_pdf_pages', 'finding_paraphrase', 'interpretation_note')
    assessments = [{k: row.get(k, '') for k in fields}
                   for row in sorted(d.conditions, key=lambda x: x['outcome_id'])]
    return {'survey_coding': rows, 'survey_assessments': assessments,
            'survey_coverage': sensitivity, 'survey_architecture': architecture, 'survey_tests': tests}


def verify(folder=DATA, write=False):
    for name, records in checked_tables(folder).items():
        filename = folder / (name + '.csv')
        if write:
            write_csv(filename, records)
        expected = [{k: (str(v) if v is not None else '') for k, v in row.items()} for row in records]
        if read_csv(filename) != expected:
            raise ValueError(f'Check {filename} before regenerating with --write')
        print(f'{name}: {len(records)} verified rows.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--data', type=type(DATA), default=DATA)
    parser.add_argument('--write', action='store_true', help='Regenerate the survey tables.')
    args = parser.parse_args()
    verify(args.data, args.write)
