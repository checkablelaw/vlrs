"""Write ../../results/ from the original run in ../published/, the corrected ../../src/run.py and ../evidence.json.

    RECHECK_WORK=$PWD/work python3 -I -B runs/ch/correction-2026-12-23/src/correct.py

A row keeps its original values unless its outcome or its target_act_from changes. Where Fedlex has replaced the file behind
source_fingerprint, the original fingerprint stays and refetched_fingerprint gives today's.
evidence.json holds a model's readings; they fill columns of their own and never the result.
../../pilot/ is read, never written: pilot-refetched.csv gives the fingerprints that differ there today.
"""
import collections
import csv
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..')
RUN = os.path.join(OUT, '..')
sys.path.insert(0, os.path.join(RUN, 'src'))
import run as R  # noqa: E402

READ_ON = '2026-12-23'
OUTCOME = ('result', 'case', 'source_in_force_from', 'target_act', 'target_last_printed', 'target_ended_on')
ADDED = ['refetched_fingerprint', 'refetched_on', 'read_from_pdf', 'read_from_pdf_sha256', 'pdf_result', 'pdf_case', 'pdf_ended_on',
         'words_in_source_from', 'case_at_words', 'words_check', 'read_by']


def load(*path):
    with open(os.path.join(*path), encoding='utf-8') as f:
        return [json.loads(line) for line in f]


def count(rows, result, case):
    keys = [(r['review'], r.get(result) or r['result'], r.get(case) or r['case']) for r in rows]
    verdicts = {}
    for v, r, c in keys:
        verdicts.setdefault(v, collections.Counter())[f'{r} / {c}'] += 1
    return {'results': dict(sorted(collections.Counter(r for _, r, _ in keys).items())),
            'results_by_case': dict(sorted(collections.Counter(f'{r} / {c}' for _, r, c in keys).items())),
            'by_their_verdict': {v: dict(sorted(c.items())) for v, c in sorted(verdicts.items())}}


def write_csv(path, cols, rows):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)


def pilot():
    R.D = R.PILOT_D
    differ = []
    for row in load(RUN, 'pilot', 'rows.jsonl'):
        now = R.decide(row, [])
        if any(row.get(k) != now.get(k) for k in OUTCOME):
            sys.exit(f"pilot row {row['id']} no longer has its published outcome")
        if row.get('source_fingerprint') != now.get('source_fingerprint'):
            differ.append({**row, 'refetched_fingerprint': now['source_fingerprint'], 'refetched_on': READ_ON})
    R.D = R.FULL_D
    write_csv(os.path.join(OUT, 'pilot-refetched.csv'), ['id', 'their_row', 'source_fingerprint', 'refetched_fingerprint', 'refetched_on'], differ)
    return len(differ)


def main():
    published = load(OUT, 'published', 'rows.jsonl')
    with open(os.path.join(OUT, 'published', 'results.csv'), encoding='utf-8') as f:
        cols = csv.DictReader(f).fieldnames
    with open(os.path.join(OUT, 'published', 'summary.json'), encoding='utf-8') as f:
        original = json.load(f)
    with open(os.path.join(OUT, 'evidence.json'), encoding='utf-8') as f:
        evidence = json.load(f)
    readings = {x['row']: x['columns'] for x in evidence['rows'] if 'columns' in x}
    reader = f"{evidence['read_by']['kind']}: {evidence['read_by']['name']}, {evidence['read_by']['on']}"
    rows, changes = [], []
    for row in published:
        calls = []
        now = R.decide(row, calls)
        changed = [k for k in OUTCOME if row.get(k) != now.get(k)]
        changes += [{'id': row['id'], 'field': k, 'published': row.get(k, ''), 'corrected': now.get(k, '')} for k in changed]
        new = dict(row)
        if changed:
            for k in ('caveat', 'target_checked', 'target_last_printed', 'target_ended_on'):
                new.pop(k, None)
            new.update({k: v for k, v in now.items() if k != 'source_fingerprint'}, K=READ_ON, calls=sorted(set(calls)))
            new['caveats'] = '; '.join(['windows_as_stated_now', 'not_authentic', 'publisher_hash_absent'] + ([now['caveat']] if now.get('caveat') else []))
        if row.get('target_act_from') != now.get('target_act_from'):
            changes.append({'id': row['id'], 'field': 'target_act_from', 'published': row['target_act_from'], 'corrected': now['target_act_from']})
            new['target_act_from'] = now['target_act_from']
        if row.get('source_fingerprint') != now.get('source_fingerprint'):
            new.update(refetched_fingerprint=now['source_fingerprint'], refetched_on=READ_ON)
        if row['id'] in readings:
            new.update(readings[row['id']], read_by=reader)
        rows.append(new)
    refetched_in_pilot = pilot()
    results = os.path.join(RUN, 'results')
    write_csv(os.path.join(results, 'results.csv'), cols + ADDED, rows)
    with open(os.path.join(results, 'rows.jsonl'), 'w', encoding='utf-8') as f:
        f.writelines(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n' for x in rows)
    write_csv(os.path.join(OUT, 'changes.csv'), ['id', 'field', 'published', 'corrected'], changes)
    summary = {**original, **count(rows, 'result', 'case'),
               'corrected_on': READ_ON,
               'with_model_read_pdfs': count(rows, 'pdf_result', 'pdf_case'),
               'read_from_pdf': sum('read_from_pdf' in x for x in rows),
               'refetched_fingerprints': sum('refetched_fingerprint' in x for x in rows)}
    summary['review'] = summary.pop('review')
    with open(os.path.join(results, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(json.dumps(summary, indent=1), 'pilot fingerprints that differ:', refetched_in_pilot, R.F.stats)


if __name__ == '__main__':
    main()
