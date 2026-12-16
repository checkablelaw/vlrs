"""Write vlrs/ for lean-eu-law from lean-eu-law/rows-<mode>.jsonl in the work folder, which date_rows.py writes.

    RECHECK_WORK=$PWD/work python3 -I -B runs/eu/src/to_vlrs.py all <out-folder>

Rows Cellar dates as ended go to results/faults.jsonl as refToInactive; undetermined rows stay there with no result
and say why in eu_undetermined; rows whose target Cellar states in force on D are no fault and go to
results/not-faults.csv (core 10.4). Writes the counts to lean-eu-law/counts-<mode>.json in the work folder.
"""
import csv
import datetime
import hashlib
import json
import os
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from date_rows import HIS, HIS_COMMIT, OUT, SEED  # noqa: E402
from register_pilot import read_by  # noqa: E402

D = '2026-12-11'
STD = '0.1.0-beta.1'
REPO = 'https://github.com/GustavFredrikson/lean-eu-law'
FAULTS, AI_READ = 'faults.jsonl', 'faults_ai_read_unproved.jsonl'
ACT_LEVEL = ' Act level: Cellar states dates for whole acts, so S and the end are those of the acts, not of articles.'
SOURCES = {'mechanical': " Dates from Cellar's metadata; no text of either act was read.",
           'unused': " Dates from Cellar's metadata; the row rests on no text of either act.",
           'reading': " S from Cellar's metadata; the end from the repealing act's words, read in its English text.",
           'disowned': " Dates from Cellar's metadata; the reading quoted above takes the register's end away.",
           'clause': " S from Cellar's metadata; the end from the repeal clause quoted above, which a program found in the "
                     "repealing act's English text."}


def source(r):
    if r['case'] == 'end_disowned_by_reading':
        return 'disowned'
    if 'a program found and no model read' in r['explanation']:
        return 'clause'
    return 'unused' if r['basis'] == 'mechanical' and r['model_read'] else r['basis']


def cited(title, celex, par):
    return short(title) + (f' (CELEX {celex})' if celex else '') + (f', {unit(par)}' if par else '')


def short(t, n=120):
    t = ' '.join(t.split())
    return t if len(t) <= n else t[:n].rstrip() + '...'


def unit(par):
    return f'Article {par}' if par else ''


def days(a, b):
    return (datetime.date.fromisoformat(a) - datetime.date.fromisoformat(b)).days


def end_compared(r):
    """Cellar's end against his repealed_date. Both name the first day the target is out of force."""
    if not r['target_ended_on']:
        return 'no_cellar_end'
    if not r['his_repealed_date']:
        return 'no_lean_eu_law_date'
    d = days(r['target_ended_on'], r['his_repealed_date'])
    return 'same' if d == 0 else 'cellar_one_day_later' if d == 1 else 'cellar_one_day_earlier' if d == -1 else (
        'cellar_later' if d > 0 else 'cellar_earlier')


def s_compared(r):
    if not r['S']:
        return 'no_cellar_s'
    if not r['his_src_valid_from']:
        return 'no_lean_eu_law_date'
    return 'same' if r['S'] == r['his_src_valid_from'] else 'cellar_earlier' if r['S'] < r['his_src_valid_from'] else 'cellar_later'


def main():
    mode, out = sys.argv[1], sys.argv[2]
    rows = [json.loads(l) for l in open(os.path.join(OUT, f'rows-{mode}.jsonl'), encoding='utf-8')]
    faults, others = [], []
    for r in rows:
        row = {'id': r['his_id'], 'family': 'reference', 'kind': 'refToInactive', 'basis': r['basis'],
               'citation': cited(r['src_title'], r['src_celex'], r['src_par']),
               'official_url': f"https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{r['src_celex']}",
               'words': r['words'],
               'target_citation': cited(r['dst_title'], r['dst_celex'], r['dst_par']),
               'explanation': r['explanation'] + ACT_LEVEL + SOURCES[source(r)],
               'lean_decl': r['lean_module'], 'as_of': D, 'as_known_on': D, 'register': 'cellar', 'jurisdiction': 'eu',
               'source_regulation': r['src_celex']}
        if r['src_par']:
            row['source_unit'] = unit(r['src_par'])
        if r['S'] and r['case'] != 'source_date_unknown':
            row['source_in_force_from'] = r['S']
        if r['dst_celex']:
            row['target_regulation'] = r['dst_celex']
        else:
            row['explanation'] = (f"lean-eu-law's row names no CELEX for the target ({r['dst_act']}), so Cellar was not asked."
                                  + ACT_LEVEL + SOURCES['mechanical'])
        if r['dst_par']:
            row['target_unit'] = unit(r['dst_par'])
        if r['result'] == 'resolved_at_other_date':
            row |= {'resolution': 'resolved_at_other_date', 'resolution_case': r['case'], 'target_ended_on': r['target_ended_on']}
        elif r['result'] == 'undetermined':
            row['eu_undetermined'] = r['case']
        if r['end_unread']:
            row['end_unread'] = r['end_unread']
        if r['cellar_dst_repealed_by']:
            row |= {'broken_by': r['cellar_dst_repealed_by'], 'broken_by_basis': 'stated'}
        row['asserted'] = 'program'
        if r['basis'] == 'reading':
            row['read_by'] = read_by(r['dst_celex'])
        row |= {'caveats': [{'kind': 'windows_as_stated_now', 'manifest_read_on': D}], 'standard': STD,
                'lean_eu_law_commit': HIS_COMMIT, 'lean_eu_law_file': 'results/faults.jsonl', 'lean_eu_law_line': r['his_line'],
                'lean_eu_law_context': r['context'], 'lean_eu_law_repealed_date': r['his_repealed_date'],
                'lean_eu_law_src_valid_from': r['his_src_valid_from'],
                'end_compared': end_compared(r), 'source_day_compared': s_compared(r)}
        (others if r['result'] == 'resolved' else faults).append(row)

    for d in ('results', 'controls'):
        os.makedirs(os.path.join(out, d), exist_ok=True)
    for name, keep in ((FAULTS, lambda r: r['basis'] != 'reading'), (AI_READ, lambda r: r['basis'] == 'reading')):
        with open(os.path.join(out, 'results', name), 'w', encoding='utf-8') as f:
            for row in faults:
                if keep(row):
                    f.write(json.dumps(row, ensure_ascii=False) + '\n')
    cols = ['id', 'basis', 'citation', 'official_url', 'words', 'target_citation', 'explanation', 'lean_decl', 'as_of',
            'as_known_on', 'register', 'jurisdiction', 'source_regulation', 'source_unit', 'source_in_force_from',
            'target_regulation', 'target_unit', 'broken_by', 'asserted', 'caveats', 'standard', 'lean_eu_law_commit',
            'lean_eu_law_file', 'lean_eu_law_line', 'lean_eu_law_context', 'lean_eu_law_repealed_date', 'lean_eu_law_src_valid_from']
    with open(os.path.join(out, 'results', 'not-faults.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore', lineterminator='\n')
        w.writeheader()
        for row in others:
            w.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, list) else v for k, v in row.items()})
    open(os.path.join(out, 'results', 'references.jsonl'), 'w').close()
    open(os.path.join(out, 'controls', 'seeded.jsonl'), 'w').close()

    src = os.path.join(HIS, 'results', 'faults.jsonl')
    form = {
        'jurisdiction': 'EU', 'scope': ['regulations', 'directives', 'decisions'], 'as_of': D, 'as_known_on': D,
        'sources': [
            {'name': 'lean-eu-law, proved faults', 'url': REPO, 'commit': HIS_COMMIT, 'file': 'results/faults.jsonl',
             'sha256': hashlib.sha256(open(src, 'rb').read()).hexdigest(), 'retrieved': D},
            {'name': 'Cellar, the Publications Office of the European Union, SPARQL endpoint', 'register': 'cellar',
             'url': 'https://publications.europa.eu/webapi/rdf/sparql', 'retrieved': D,
             'note': 'Act metadata: entry into force, document date, end of validity, in-force flag, repealed by. Rows with basis '
                     "reading take the target's end from the repealing act's English text, served by Cellar's content negotiation."}],
        'levels': ['references'], 'prover': 'none (Cellar metadata lookups)', 'results': 'results/',
        'result_files': [
            {'file': f'results/{FAULTS}', 'basis': 'mechanical',
             'note': "Rows dated from Cellar's metadata, some with the day a repeal clause names, found by a program. "
                     "No row quotes or rests on an AI model's reading."},
            {'file': f'results/{AI_READ}', 'basis': 'reading',
             'note': "Rows whose end rests on an AI model's reading of the repealing act. No person has checked them. "
                     "read_by, from the 0.1.0-beta.2 draft, says a model read it, and which model and on what day where "
                     "that was recorded."},
            {'file': 'results/not-faults.csv', 'basis': 'mechanical',
             'note': 'Rows whose target Cellar flags in force on as_of: no fault.'}],
        'licence': {'data': 'CC0-1.0'}}
    with open(os.path.join(out, 'formalisation.json'), 'w', encoding='utf-8') as f:
        json.dump(form, f, ensure_ascii=False, indent=2)
        f.write('\n')

    allr = faults + others
    c = {'rows': len(rows), 'faults_file': sum(r['basis'] != 'reading' for r in faults),
         'ai_read_file': sum(r['basis'] == 'reading' for r in faults), 'not_faults': len(others), 'seed': SEED,
         'by_result': dict(Counter(r.get('resolution_case') or ('undetermined:' + r['eu_undetermined'] if 'eu_undetermined' in r
                                    else 'in_force_on_D') for r in allr).most_common()),
         'by_context': {k: dict(Counter(r.get('resolution_case') or r.get('eu_undetermined') or 'in_force_on_D'
                                        for r in allr if r['lean_eu_law_context'] == k).most_common()) for k in ('live', 'redirected')},
         'end_compared': dict(Counter(r['end_compared'] for r in allr).most_common()),
         'source_day_compared': dict(Counter(r['source_day_compared'] for r in allr).most_common()),
         'source_placeholder_1001': sum(1 for r in rows if '1001-01-01' in r['cellar_src_entry_into_force']),
         'pairs': len({(r['src_celex'], r['dst_celex']) for r in rows}),
         'acts': len({r['src_celex'] for r in rows} | {r['dst_celex'] for r in rows})}
    with open(os.path.join(OUT, f'counts-{mode}.json'), 'w', encoding='utf-8') as f:
        json.dump(c, f, indent=1)
        f.write('\n')
    print(json.dumps(c, indent=1))


if __name__ == '__main__':
    main()
