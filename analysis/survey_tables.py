"""Calculate the analytical summaries from a single table of included papers."""
import argparse
from collections import Counter
from dataset import DATA, MECHANISMS, Survey, read_csv, write_csv


cats = dict(zip("RGOLC", MECHANISMS))


def as_set(value):
    return set(value.split('|')) - {'-'}


def summary(name,rr):
    m=[z for z in rr if len(as_set(z['active']))>=2 and z['technical']=='yes']
    c=[z for z in m if z['common']=='yes']
    l=[z for z in rr if z['learner']=='yes']
    return dict(sample=name,papers=len(rr),**{k:sum(k in as_set(z['active']) for z in rr) for k in cats},
        active=sum(z['active']!='-' for z in rr),tested=sum(z['tested']!='-' for z in rr),
        technical=sum(z['technical']=='yes' for z in rr),multi=len(m),
        none_anywhere=sum(z['tested']=='-' for z in m),
        partial_anywhere=sum(z['tested']!='-' and as_set(z['active'])!=as_set(z['tested']) for z in m),
        complete_anywhere=sum(as_set(z['active'])==as_set(z['tested']) for z in m),
        decision=len(c),anywhere=sum(z['tested']!='-' for z in c),on_decision=sum(z['action_tests']!='-' for z in c),
        complete_decision=sum(as_set(z['action_tests'])==as_set(z['active']) for z in c),
        varied=sum(z['action_comparisons']!='-' for z in c),
        learner_input=sum('L' in z['active'] for z in c),learner_change=sum('L' in z['action_comparisons'] for z in c),
        scores=len(l),decision_and_scores=sum(z['learner']=='yes' for z in c),
        decision_test_and_scores=sum(z['learner']=='yes' and z['action_tests']!='-' for z in c),
        active_scores=sum(z['active']!='-' for z in l),delayed=sum(z['delayed']=='yes' for z in l),
        component=sum(z['learner_comparison'] in ('narrow','module') for z in l),
        single=sum(z['learner_comparison']=='narrow' for z in l),policy=sum(z['learner_comparison']!='none' for z in l))


def checked_tables(folder):
    d = Survey(folder)
    records = d.papers
    tests = []
    for i, paper in sorted(records.items()):
        for col, levels in [('active', (4, 5)), ('tested', (5,))]:
            mask = {c for c, m in zip('RGOLC', MECHANISMS) if d.levels[i][m] in levels}
            if mask != set(paper[col].split('|')) - {'-'}:
                raise ValueError(f'{i} has conflicting {col} and grounding levels')
        for col, values in [('technical', d.technical), ('learner', d.outcome['human_learning'])]:
            if (i in values) != (paper[col] == 'yes'):
                raise ValueError(f'{i} has conflicting {col} labels')
        if not d.purposes[i]['purpose_groups']:
            raise ValueError('Missing purpose for ' + i)
        for c, m in zip('RGOLC', MECHANISMS):
            if i not in d.technical or i not in d.operational[m]:
                continue
            tests.append(dict(study_id=i, mechanism=m, level=d.levels[i][m],
                              test_type=d.tests[i, m], common_decision=paper['common'],
                              tested_at_decision='yes' if c in paper['action_tests'] else 'no',
                              component_at_decision='yes' if c in paper['action_comparisons'] else 'no'))
    if len(d.ids) != 265 or len(set(r['outcome_id'] for r in d.conditions)) != len(d.conditions):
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
    contrast_rows = read_csv(folder / 'independent_variation.csv')
    flags = {(r['study_id'], r['mechanism']): r['separate_variation'] for r in contrast_rows}
    eligible_pairs = {key for key, t in d.tests.items() if t == 'comparison'}
    if (len(flags) != len(contrast_rows) or set(flags) != eligible_pairs or
            not set(flags.values()) <= {'yes', 'no', 'unclear'} or
            not all(r['source_location'].strip() and r['reason'].strip() for r in contrast_rows)):
        raise ValueError('Check component-level source notes and separate variation')

    def coverage(rule, pool, kinds, combine=False):
        counts = Counter()
        for s in pool:
            used, tested = set(), set()
            for m in MECHANISMS:
                if s not in d.operational[m]:
                    continue
                key = 'graph_or_ontology' if combine and m in ('knowledge_graph', 'ontology_semantic_web') else m
                used.add(key)
                if d.tests[s, m] in kinds and (rule != 'separate_variation' or flags[s, m] == 'yes'):
                    tested.add(key)
            if len(used) >= 2:
                counts['all' if used == tested else 'some' if tested else 'none'] += 1
        sensitivity.append(dict(rule=rule, papers=sum(counts.values()), none=counts['none'],
                                some=counts['some'], all=counts['all']))
    all_types = {'representation', 'output', 'fidelity', 'comparison'}
    coverage('any_direct_test', multi, all_types)
    coverage('exclude_representation_only', multi, all_types - {'representation'})
    coverage('component_comparison', multi, {'comparison'})
    coverage('separate_variation', multi, {'comparison'})
    coverage('omit_uncertain_grounding', {s for s in multi if None not in d.levels[s].values()}, all_types)
    coverage('merge_graph_and_ontology', multi, all_types, True)
    totals, inputs = [], []

    def tabulate(label, sample):
        totals.append(summary(label, sample))
        shared = [r for r in sample if r['common'] == 'yes']
        for k, m in cats.items():
            inputs.append(dict(sample=label, mechanism=m, **{
                f: sum(k in r[f] for r in shared)
                for f in ('active', 'tested', 'action_tests', 'action_comparisons')}))
    for name, ids in d.samples().items():
        if name == 'without_uncertain_mechanisms':
            continue
        label = 'full' if name == 'overall' else name
        tabulate(label, [records[s] for s in ids])

    # The alternative assumes that the debate conveys learner information
    # to the evaluator. Macro F1 still tests only the classification criteria.
    hpo = records['S080']
    decision = d.evidence['S080']['decision']
    if (hpo['common'], hpo['active'], hpo['tested'], decision['inputs']) != ('no', 'L|C', 'C', 'C'):
        raise ValueError('Check HPO transfer and system-level test codes')
    inferred = dict(hpo, common='yes', action_tests=decision['inputs'])
    tabulate('with_inferred_hpo_transfer', [inferred if s == 'S080' else r for s, r in records.items()])

    headline = totals[0]
    for field in ('none', 'some', 'all'):
        key = dict(none='none_anywhere', some='partial_anywhere', all='complete_anywhere')[field]
        if sensitivity[0][field] != int(headline[key]):
            raise ValueError(f'Check the {field} coverage count')
    if sum(r['tested'] for r in architecture) != int(headline['on_decision']):
        raise ValueError('Check the decision linkage')
    expected = {(r['study_id'], r['mechanism']): r for r in tests}
    for record in read_csv(folder / 'survey_tests.csv'):
        key = (record['study_id'], record['mechanism'])
        if any(record[k] != str(v) for k, v in expected[key].items()):
            raise ValueError(f'Check the technical evidence for {key}')
    return {'survey_counts': totals, 'survey_inputs': inputs, 'survey_coverage': sensitivity,
            'survey_architecture': architecture}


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
