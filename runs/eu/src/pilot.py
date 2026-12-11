"""Pilot: the 20 class A rows plus 40 domain rows drawn with seed 20261211, each read through Bron.

    python3 -I -B runs/eu/src/pilot.py          # BRON_OFFLINE=1 replays from work/cache/eu/bron/ only

Writes runs/eu/pilot/sample.csv, runs/eu/pilot/rows.jsonl and runs/eu/pilot/results.csv.
D and K are both RUN_DAY. Every result names its basis.
"""
import csv
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bron  # noqa: E402

ROOT = bron.ROOT
OUT = os.path.join(ROOT, 'runs', 'eu', 'pilot')
RUN_DAY = '2026-12-11'
SEED = 20261211
DOMAINS = ('digital', 'consumer', 'transport', 'agriculture')
VLRS_CAVEAT = {'no_zicht_window': 'no_shown_window', 'consolidation_not_authentic': 'not_authentic',
               'not_commenced': 'not_commenced', 'retroactive': 'retroactive', 'truncated': 'truncated'}


def number_forms(celex):
    """The ways the Official Journal writes an act's number, as text a program can look for."""
    m = re.fullmatch(r'3(\d{4})([RLD])(\d{4})', celex)
    if not m:
        return []
    year, kind, n = int(m.group(1)), m.group(2), str(int(m.group(3)))
    yy = f'{year % 100:02d}'
    if kind == 'D' and year < 2015:
        forms = [f'{year}/{n}', f'{n}/{year}'] + ([f'{yy}/{n}', f'{n}/{yy}'] if year < 1999 else [])
    elif kind == 'R' and year < 2015:
        forms = [f'{n}/{year}'] + ([f'{n}/{yy}'] if year < 1999 else [])
    else:
        forms = [f'{year}/{n}'] + ([f'{yy}/{n}'] if year < 1999 else [])
    return forms


def cites(text, forms):
    return [f for f in forms if re.search(r'(?<![\d/])' + re.escape(f) + r'(?![\d])(?!/\d)', text)]


def expressions(celex):
    r = bron.get(f'/regulations/celex:{celex}')
    if r['status'] != 200:
        return r, None
    e = bron.get(f'/regulations/celex:{celex}/expressions', {'limit': 'none'})
    return r, e


def at(exprs, day):
    """The held renditions whose in-force window holds day, as Bron lists them."""
    out = []
    for x in exprs:
        f, u = x['in_force'].get('from'), x['in_force'].get('until')
        if f and f <= day and (not u or day <= u) and not x.get('withdrawn'):
            out.append(x)
    return out


def parts(celex, day, rendition=None):
    """Every part Bron reads (recitals, articles, annexes) of the rendition on day, or of the named rendition."""
    q = {'rendition': rendition} if rendition else {'as_of': day, 'as_known_on': day}
    return bron.get(f'/regulations/celex:{celex}/parts', {**q, 'rendered': 'true', 'limit': 'none'})


def unit_number(u):
    m = re.match(r'(art|annex)\.? ([0-9a-zA-Z]+)', u or '')
    return (m.group(1), m.group(2)) if m else (None, None)


def sample():
    rows = list(csv.DictReader(open(os.path.join(ROOT, 'runs', 'eu', 'input.csv'), encoding='utf-8')))
    a = [r for r in rows if r['list'] == 'class_a']
    pool = [r for r in rows if r['list'] in DOMAINS]
    drawn = sorted(random.Random(SEED).sample(pool, 40), key=lambda r: r['id'])
    for r in a:
        r['pilot_set'] = 'class_a'
    for r in drawn:
        r['pilot_set'] = 'random'
    return a + drawn, len(pool)


def read(r):
    s, t = r['source'], r['target']
    out = {'id': r['id'], 'pilot_set': r['pilot_set'], 'list': r['list'], 'reported_as': r['reported_as'], 'checker_status': r['checker_status'],
           'source': s, 'source_unit': r['source_unit'], 'target': t, 'target_unit': r['target_unit'], 'D': RUN_DAY, 'K': RUN_DAY,
           'calls': [], 'bron_caveats': [], 'vlrs_caveats': [], 'notes': []}
    forms = number_forms(t)
    out['target_number_forms'] = forms

    sr, se = expressions(s)
    out['calls'] += [sr['url']] + ([se['url']] if se else [])
    if sr['status'] != 200:
        out['source_in_bron'] = f'{sr["status"]} {(sr["body"] or {}).get("error", {}).get("code")}'
    else:
        ex = se['body']['data']
        out['source_in_bron'] = 'held'
        out['source_renditions'] = len(ex)
        out['source_renditions_held'] = sum(1 for x in ex if x.get('held'))
        out['source_bron_type'] = sr['body']['data'].get('type')
        cur = at(ex, RUN_DAY)
        out['source_rendition_on_D'] = [x['label'] for x in cur]
        p = parts(s, RUN_DAY)
        out['calls'].append(p['url'])
        if p['status'] != 200:
            code = (p['body'] or {}).get('error', {}).get('code')
            out['notes'].append(f'source on D: {p["status"]} {code}')
            held = [x['label'] for x in cur if x.get('held')]
            if code == 'rendition_not_held' and held:
                p = parts(s, RUN_DAY, held[-1])
                out['calls'].append(p['url'])
                out['vlrs_extra'] = ['renditions_unread']
                out['notes'].append(f'read the held rendition {held[-1]} by its label instead; '
                                    f'not held on D: {[x["label"] for x in cur if not x.get("held")]}')
        found = []
        if p['status'] == 200:
            d = p['body']['data']
            out['source_rendition'] = d['expression']['label']
            out['source_rendition_from'] = d['expression']['in_force'].get('from')
            for c in p['body'].get('caveats', []):
                out['bron_caveats'].append({'on': 'source', **c})
            for a in d.get('parts', []):
                hit = cites(a.get('rendered') or '', forms)
                if hit:
                    found.append({'unit': f'{"art." if a["kind"] == "article" else a["kind"]} {a.get("number")}', 'forms': hit})
        out['words_found_in'] = found
        if not found and out.get('source_rendition', '').startswith('0'):
            q = parts(s, RUN_DAY, s)
            out['calls'].append(q['url'])
            out['words_found_in_act_as_adopted'] = [
                {'unit': f'{"art." if a["kind"] == "article" else a["kind"]} {a.get("number")}', 'forms': cites(a.get('rendered') or '', forms)}
                for a in ((q['body'].get('data') or {}).get('parts', []) if q['status'] == 200 else []) if cites(a.get('rendered') or '', forms)]
            if q['status'] != 200:
                out['notes'].append(f'act as adopted: {q["status"]} {(q["body"] or {}).get("error", {}).get("code")}')
        named = unit_number(r['source_unit'])
        if named[0]:
            want = f'{"art." if named[0] == "art" else "annex"} {named[1]}'
            out['report_unit_found'] = any(w['unit'] == want for w in found)

    tr, te = expressions(t)
    out['calls'] += [tr['url']] + ([te['url']] if te else [])
    if tr['status'] != 200:
        out['target_in_bron'] = f'{tr["status"]} {(tr["body"] or {}).get("error", {}).get("code")}'
    else:
        ex = te['body']['data']
        out['target_in_bron'] = 'held'
        out['target_renditions'] = [{'label': x['label'], 'in_force': x['in_force'], 'held': x.get('held')} for x in ex]
        out['target_rendition_on_D'] = [x['label'] for x in at(ex, RUN_DAY)]
    return out


def decide(o):
    """VLRS core 6.5, in its order, on what Bron gave. Returns (resolution, case_or_reason, basis, explanation)."""
    if o.get('target_in_bron') != 'held':
        return ('undetermined', 'target_regulation_unread', 'mechanical',
                f'Bron answers {o["target_in_bron"]} for celex:{o["target"]}. eu-law-lean read the act from Cellar, so the register knows it; '
                'Bron holds only acts Cellar flags in force, so no rendition of the target is held and no coverage can be stated.')
    return ('undetermined', 'outside_core: act_level_reference', 'mechanical',
            f'Bron holds celex:{o["target"]}, with {o["target_rendition_on_D"] or "no rendition"} in force on D. The reference names the act, '
            'not a unit, and core 6.1 and 6.3 need a unit to print, so no core result applies. No core reason names this; see ANNEX-QUESTIONS.md.')


def main():
    os.makedirs(OUT, exist_ok=True)
    rows, pool = sample()
    with open(os.path.join(OUT, 'sample.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=['id', 'pilot_set', 'list', 'reported_as', 'checker_status', 'source', 'source_unit', 'target', 'target_unit', 'file', 'line'], extrasaction='ignore')
        w.writeheader()
        w.writerows(rows)
    print(f'sample: {sum(r["pilot_set"] == "class_a" for r in rows)} class A rows, 40 drawn from {pool} domain rows with seed {SEED}')
    res = []
    for r in rows:
        o = read(r)
        o['resolution'], o['case_or_reason'], o['basis'], o['explanation'] = decide(o)
        o['vlrs_caveats'] = sorted({VLRS_CAVEAT[c['kind']] for c in o['bron_caveats'] if c['kind'] in VLRS_CAVEAT} | set(o.get('vlrs_extra', [])))
        res.append(o)
        print(o['id'], o['source'], o.get('source_in_bron'), o['target'], o.get('target_in_bron'), o['resolution'], o['case_or_reason'],
              [w['unit'] for w in o.get('words_found_in', [])])
    with open(os.path.join(OUT, 'rows.jsonl'), 'w', encoding='utf-8') as f:
        for o in res:
            f.write(json.dumps(o, ensure_ascii=False, sort_keys=True) + '\n')
    cols = ['id', 'pilot_set', 'list', 'reported_as', 'checker_status', 'source', 'source_unit', 'target', 'target_unit', 'D', 'K',
            'source_in_bron', 'source_rendition', 'words_found_in', 'report_unit_found', 'target_in_bron', 'resolution', 'case_or_reason', 'basis',
            'vlrs_caveats', 'bron_caveats', 'explanation']
    with open(os.path.join(OUT, 'results.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for o in res:
            w.writerow({**o, 'words_found_in': '; '.join(f'{x["unit"]} ({",".join(x["forms"])})' for x in o.get('words_found_in', []))
                        + ''.join(f'; as adopted only: {x["unit"]}' for x in o.get('words_found_in_act_as_adopted', [])),
                        'vlrs_caveats': ' '.join(o['vlrs_caveats']),
                        'bron_caveats': ' '.join(sorted({c['kind'] for c in o['bron_caveats']}))})
    print('bron', bron.stats)


if __name__ == '__main__':
    main()
