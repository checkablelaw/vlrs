"""Recount the Swiss trial run's 304 rows with the corrected ../../src/run.py. Nothing in ../../ is written.

    RECHECK_WORK=$PWD/work python3 -I -B runs/ch/correction-2026-12-23/src/correct.py

A row keeps its published values unless its outcome changes. Where Fedlex has replaced the file behind
source_fingerprint, the published fingerprint stays and refetched_fingerprint gives today's.
evidence.json holds the readings; they fill columns of their own and never the result.
"""
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, '..', '..')
OUT = os.path.join(HERE, '..')
sys.path.insert(0, os.path.join(RUN, 'src'))
import run as R  # noqa: E402

READ_ON = '2026-12-23'
OUTCOME = ('result', 'case', 'source_in_force_from', 'target_act', 'target_last_printed', 'target_ended_on')
ADDED = ['refetched_fingerprint', 'refetched_on', 'read_from_pdf', 'read_from_pdf_sha256', 'pdf_result', 'pdf_case', 'pdf_ended_on',
         'words_in_source_from', 'case_at_words', 'words_check', 'read_by']


def count(pairs):
    pairs = list(pairs)
    return {'rows': len(pairs), 'results': dict(sorted(collections.Counter(r for r, _ in pairs).items())),
            'results_by_case': dict(sorted(collections.Counter(f'{r} / {c}' for r, c in pairs).items()))}


def write(name, cols, rows):
    with open(os.path.join(OUT, name), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def main():
    with open(os.path.join(RUN, 'results', 'rows.jsonl'), encoding='utf-8') as f:
        published = [json.loads(line) for line in f]
    with open(os.path.join(RUN, 'results', 'results.csv'), encoding='utf-8') as f:
        cols = csv.DictReader(f).fieldnames
    with open(os.path.join(OUT, 'evidence.json'), encoding='utf-8') as f:
        evidence = json.load(f)
    readings = {x['row']: x['columns'] for x in evidence['rows'] if 'columns' in x}
    reader = f"{evidence['read_by']['kind']}: {evidence['read_by']['name']}, {evidence['read_by']['on']}"
    rows, changes = [], []
    for row in published:
        now = R.decide(row, [])
        changed = [k for k in OUTCOME if row.get(k) != now.get(k)]
        changes += [{'id': row['id'], 'field': k, 'published': row.get(k, ''), 'candidate': now.get(k, '')} for k in changed]
        new = dict(row)
        if changed:
            for k in ('caveat', 'target_checked', 'target_last_printed', 'target_ended_on'):
                new.pop(k, None)
            new.update({k: v for k, v in now.items() if k != 'source_fingerprint'})
            new['caveats'] = '; '.join(['windows_as_stated_now', 'not_authentic', 'publisher_hash_absent'] + ([now['caveat']] if now.get('caveat') else []))
        if row.get('source_fingerprint') != now.get('source_fingerprint'):
            new.update(refetched_fingerprint=now['source_fingerprint'], refetched_on=READ_ON)
        if row['id'] in readings:
            new.update(readings[row['id']], read_by=reader)
        rows.append(new)
    write('results.csv', cols + ADDED, rows)
    write('changes.csv', ['id', 'field', 'published', 'candidate'], changes)
    summary = {'status': 'Correction candidate, not published and not reviewed. A trial run under no annex.', 'D': R.D, 'read_on': READ_ON,
               'published': count((x['result'], x['case']) for x in published),
               'candidate': count((x['result'], x['case']) for x in rows),
               'candidate_with_pdfs': count((x.get('pdf_result') or x['result'], x.get('pdf_case') or x['case']) for x in rows),
               'refetched_fingerprints': sum('refetched_fingerprint' in x for x in rows),
               'read_from_pdf': sum('read_from_pdf' in x for x in rows)}
    with open(os.path.join(OUT, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(json.dumps(summary, indent=1), R.F.stats)


if __name__ == '__main__':
    main()
