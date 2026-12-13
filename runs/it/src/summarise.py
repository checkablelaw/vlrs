"""Write runs/it/results/rows.csv, reads.csv, pilot-compare.csv and summary.json from results/rows.jsonl."""
import collections
import csv
import datetime as dt
import json
import os
import re

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
RES = os.path.join(ROOT, 'runs', 'it', 'results')
HEAD = '9b8405d0da6652b0a49989480425d9c7cbe65e55'

rows = [json.loads(l) for l in open(os.path.join(RES, 'rows.jsonl'), encoding='utf-8')]
inp = {r['id']: r for r in csv.DictReader(open(os.path.join(ROOT, 'runs', 'it', 'input.csv'), encoding='utf-8'))}
COLS = ['id', 'category', 'their_class', 'grade', 'pilot', 'words', 'target_unit', 'result', 'case', 'because',
        'source_in_force_from', 'words_in_source_from', 'case_at_words_day', 'words_since_limit', 'target_ended_on',
        'their_break_date', 'target_end_marker', 'broken_by_basis', 'marker_on_d_from', 'coverage_from',
        'earliest_target_version_read_from', 'target_state_on_2027_01_01', 'words_in_source_on_D', 'number_in_words',
        'comma_in_words', 'register_link', 'explanation', 'pages_read']
with open(os.path.join(RES, 'rows.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=COLS)
    w.writeheader()
    for r in rows:
        out = {k: r.get(k) for k in COLS}
        out['their_break_date'] = inp[r['id']]['their_break_date']
        out['number_in_words'] = (r.get('tag_check') or {}).get('number_in_words')
        out['comma_in_words'] = (r.get('tag_check_comma') or {}).get('number_in_words')
        out['pages_read'] = len(r.get('reads', []))
        w.writerow(out)
with open(os.path.join(RES, 'reads.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['id', 'why', 'asked', 'url', 'status', 'state', 'from', 'to',
                                      'fingerprint', 'retrieved'])
    w.writeheader()
    for r in rows:
        for x in r.get('reads', []):
            w.writerow({'id': r['id'], **{k: x.get(k) for k in w.fieldnames if k != 'id'}})


def key(r):
    return '|'.join([r.get('result') or '', r.get('case') or r.get('because') or ''])


def group(r):
    if r['category'] != 'rinvio_a_norma_abrogata':
        return r['category']
    return 'rinvio_a_norma_abrogata|' + (r.get('their_class') or 'none')


other = [r for r in rows if r.get('result') == 'resolved_at_other_date']
summary = {
    'what': 'a trial run under no annex, not reviewed',
    'review': 'Not reviewed. No person and no second model has read these results. An AI model working as an agent '
              'for Steddle read the five worked examples in REPORT.md, the start days of E00064, E00070 and E00318, '
              'the 14 rows checked against their pages after the reader fixes, and E00726, as REPORT.md says under '
              "'Who read'. The session that worked on the run on 13 December ran Claude Opus 5.5; which model ran "
              'its turns of 11 December is not recorded.',
    'source': {'repository': 'https://github.com/dg996/dvns-law', 'commit': HEAD,
               'list': 'risultati/errori.csv, blocco statale_vigente, the three reference categories'},
    'as_of': '2026-12-08',
    'D': '2026-12-08',
    'annex': None,
    'rows': len(rows),
    'rows_expected': len(inp),
    'by_their_category_and_class': {g: dict(collections.Counter(key(r) for r in rows if group(r) == g))
                                    for g in sorted({group(r) for r in rows})},
    'results': dict(collections.Counter(r.get('result') for r in rows)),
    'results_by_case': dict(collections.Counter(key(r) for r in rows)),
    'S_against_words_day': dict(collections.Counter(
        (r.get('case') or '') + ' -> ' + (r.get('case_at_words_day') or ('walk_limit' if r.get('words_since_limit') else ''))
        for r in other)),
    'words_since_limit': sum(1 for r in rows if r.get('words_since_limit')),
    'broken_by_basis': dict(collections.Counter(r.get('broken_by_basis') or 'none' for r in other)),
    'marker_act_equals_their_note': None,
    'number_in_words_false': sum(1 for r in rows if (r.get('tag_check') or {}).get('number_in_words') is False),
    'comma_in_words_false': sum(1 for r in rows if (r.get('tag_check_comma') or {}).get('number_in_words') is False),
    'words_not_in_source_on_D': sorted(r['id'] for r in rows if r.get('words_in_source_on_D') is False),
    'read_failed': sorted(r['id'] for r in rows if r.get('because') == 'read_failed'),
    'pages_read': sum(len(r.get('reads', [])) for r in rows),
    'distinct_pages': len({x['url'] for r in rows for x in r.get('reads', [])}),
}

def act(s):
    m = re.search(r'(\d{1,2})\s+([A-Z]+)\s+(\d{4}),\s*N\.\s*(\d+)', s or '')
    return m and m.groups()


same = collections.Counter(act(inp[r['id']]['their_note']) == act(r.get('target_end_marker')) for r in other
                           if r.get('target_end_marker'))
summary['marker_act_equals_their_note'] = {'same': same[True], 'differs': same[False]}
lags = sorted((dt.date.fromisoformat(r['target_ended_on']) - dt.date.fromisoformat(inp[r['id']]['their_break_date'])).days
              for r in other if r.get('target_ended_on') and inp[r['id']]['their_break_date'])
if lags:
    summary['days_from_their_break_date_to_target_ended_on'] = {
        'n': len(lags), 'min': lags[0], 'median': lags[len(lags) // 2], 'max': lags[-1],
        'zero': lags.count(0), 'negative': sum(1 for x in lags if x < 0), 'over_365': sum(1 for x in lags if x > 365)}

pilot_path = os.path.join(RES, 'pilot-5fec1e8.jsonl')
if os.path.exists(pilot_path):
    old = {json.loads(l)['id']: json.loads(l) for l in open(pilot_path, encoding='utf-8')}
    cmp_rows = []
    for r in rows:
        if r['id'] in old:
            o = old[r['id']]
            cmp_rows.append({'id': r['id'], 'pilot': r['pilot'], 'their_class_now': r.get('their_class'),
                             'result_pilot': key(o), 'result_now': key(r), 'same': key(o) == key(r)})
    with open(os.path.join(RES, 'pilot-compare.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(cmp_rows[0]))
        w.writeheader()
        w.writerows(cmp_rows)
    summary['pilot_rows_same_result'] = sum(1 for c in cmp_rows if c['same'])
    summary['pilot_rows'] = len(cmp_rows)

with open(os.path.join(RES, 'summary.json'), 'w', encoding='utf-8') as f:
    json.dump(summary, f, indent=1, ensure_ascii=False)
print(json.dumps(summary, indent=1, ensure_ascii=False))
