"""The 60 pilot rows again, with each target read straight from the EU's register (Cellar), not through Bron.

    python3 -I -B runs/eu/src/register_pilot.py      # REGISTER_OFFLINE=1 and BRON_OFFLINE=1 replay from the caches

Reads runs/eu/pilot/rows.jsonl (the Bron reading). Writes runs/eu/pilot/register-results.csv and register-rows.jsonl.
Every row says 'read from the register, not through Bron'. D = K = 2026-12-11.
"""
import csv
import datetime
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bron  # noqa: E402
import register as R  # noqa: E402

ROOT = R.ROOT
PILOT = os.path.join(ROOT, 'runs', 'eu', 'pilot')
D = '2026-12-11'
MARK = 'read from the register, not through Bron'


def day_after(d):
    return (datetime.date.fromisoformat(d) + datetime.timedelta(days=1)).isoformat()


def meta(celex):
    r, rows = R.sparql('SELECT ?p ?o WHERE { ?w cdm:resource_legal_id_celex "%s"^^xsd:string . ?w ?p ?o . '
                       'FILTER(isLiteral(?o)) }' % celex)
    m = {'celex': celex, 'calls': [r['url']], 'status': r['status'], 'in_force': [], 'end_of_validity': [], 'entry_into_force': [],
         'document': []}
    for x in rows:
        p = x['p'].split('#')[-1]
        if p == 'work_date_document':
            m['document'].append(x['o'])
        elif p == 'resource_legal_in-force':
            m['in_force'].append(x['o'])
        elif p == 'resource_legal_date_end-of-validity':
            m['end_of_validity'].append(x['o'])
        elif p == 'resource_legal_date_entry-into-force':
            m['entry_into_force'].append(x['o'])
    r, rows = R.sparql('SELECT ?p ?rc WHERE { ?w cdm:resource_legal_id_celex "%s"^^xsd:string . ?r ?p ?w . '
                       '?r cdm:resource_legal_id_celex ?rc . VALUES ?p { cdm:resource_legal_repeals_resource_legal '
                       'cdm:resource_legal_implicitly_repeals_resource_legal cdm:act_consolidated_based_on_resource_legal } }' % celex)
    m['calls'].append(r['url'])
    m['repealed_by'] = sorted({x['rc'] for x in rows if 'repeals' in x['p']})
    m['consolidations'] = sorted({x['rc'] for x in rows if 'consolidated' in x['p']})
    m['known'] = bool(m['in_force'] or m['entry_into_force'] or m['end_of_validity'])
    for k in ('in_force', 'end_of_validity', 'entry_into_force', 'document'):
        m[k] = sorted(set(m[k]))
    return m


def text(celex):
    """The English text of the act as the register serves it by content negotiation, tags removed."""
    r = R.get(f'http://publications.europa.eu/resource/celex/{celex}', 'application/xhtml+xml, text/html;q=0.9', 'eng')
    t = re.sub(r'(?s)<(script|style)[^>]*>.*?</\1>', ' ', r['text'])
    t = re.sub(r'<[^>]+>', ' ', t)
    return r, re.sub(r'\s+', ' ', t)


def unit_present(t, unit):
    """Whether the act's text has a heading for the unit, e.g. 'Article 141' or 'ANNEX II'. A reading aid, not a parse."""
    m = re.match(r'(art|annex)\.? ([0-9A-Za-z]+)', unit)
    if not m:
        return None
    word = 'Article' if m.group(1) == 'art' else 'ANNEX'
    return bool(re.search(rf'\b{word} {re.escape(m.group(2))}\b(?![0-9A-Za-z])', t, re.I if word == 'ANNEX' else 0))


def source_s(celex, forms):
    """S: the source act's earliest entry into force, where the act as adopted already names the target; else unknown."""
    m = meta(celex)
    p = bron.get(f'/regulations/celex:{celex}/parts', {'rendition': celex, 'rendered': 'true', 'limit': 'none'})
    adopted = None
    if p['status'] == 200:
        body = ' '.join((x.get('rendered') or '') for x in p['body']['data']['parts'])
        adopted = any(re.search(r'(?<![\d/])' + re.escape(f) + r'(?![\d])(?!/\d)', body) for f in forms)
    return m, adopted, p['url']


FIRST_ACT = '1951-04-18'
MONTHS = ('January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December')


def title_day(title):
    """The date an act's title prints for the act itself ('... of 4 December 2001 ...'), as a list of at most one."""
    m = re.search(r'\bof (\d{1,2}) (%s) (\d{4})\b' % '|'.join(MONTHS), title or '')
    return [f'{m[3]}-{MONTHS.index(m[2]) + 1:02d}-{int(m[1]):02d}'] if m else []


def floor(m):
    """The earliest day an entry into force of the act can have: its own document date and the date its title prints,
    and never before the ECSC Treaty. Cellar's document date is sometimes a day before the date in the title."""
    return max([FIRST_ACT] + m.get('document', [])[:1] + m.get('title', []))


def source_day(s_meta):
    """S: the earliest date the register lists as entry into force that falls on or after the act's own date (floor).
    Cellar lists application dates under the same property, and these can lie before the act; placeholders such as
    1001-01-01 and 1002-02-02 lie before any act."""
    days = [d for d in s_meta['entry_into_force'] if d >= floor(s_meta)]
    return min(days) if days else None


def decide(o, t, s_meta, adopted):
    """Core 6.5 in its order, on the register's own dates. P is the target act's validity, from entry into force to end."""
    if not t['known']:
        return 'undetermined', 'target_regulation_unknown', '', 'The register knows no act under this CELEX.'
    eov = sorted(t['end_of_validity'])
    if t['in_force'] == ['0'] and all(e.startswith('9999') for e in eov):
        eov = []
    if not eov:
        if '1' in t['in_force']:
            return 'resolved', 'act_level', '', 'The register flags the act in force and states no end of validity.'
        return 'undetermined', 'end_not_stated', '', 'The register flags the act not in force but states no end of validity.'
    if all(e >= D for e in eov):
        return 'resolved', 'act_level', '', f'The register states an end of validity of {", ".join(eov)}, after D.'
    s = source_day(s_meta)
    if s is None or adopted is False:
        why = ('the act as adopted does not name the target, so the reference came by amendment on a day this reading did not trace'
               if adopted is False else
               f'the register lists {", ".join(s_meta["entry_into_force"])} as entry into force of the source, none of them on or '
               f'after {floor(s_meta)}, the act\'s own date or the earliest an act can have'
               if s_meta['entry_into_force'] else 'the register states no entry into force for the source')
        return 'undetermined', 'source_date_unknown', '', f'S is unknown: {why}.'
    if s < floor(t):
        return ('undetermined', 'source_before_target', '',
                f'S is {s}, before {floor(t)}, the date of the cited act itself, so the reference came by a later amendment '
                f'on a day this reading did not trace.')

    def case(e):
        ended = day_after(e) if not e.startswith('9999') else '9999-12-31'
        if ended > D:
            return 'resolved', 'act_level', ''
        return ('resolved_at_other_date', 'ended_after_source' if ended > s else 'ended_on_source_date' if ended == s
                else 'ended_before_source', ended)

    cases = {e: case(e) for e in eov}
    if len(eov) > 1:
        return ('undetermined', 'several_ends_stated', '',
                f'The register states {len(eov)} ends of validity ({", ".join(eov)}), and no reading of the repealing act '
                f'settles which holds: ' + '; '.join(f'{e} gives {c[0]}/{c[1]}' for e, c in cases.items()) + f'. S is {s}.')
    res, cs, ended = cases[eov[0]]
    return res, cs, ended, f'The register states an end of validity of {eov[0]}, so the act ended {ended}; S is {s}.'


READINGS = {
    '32008L0048': ('32023L2225', 'Article 47', 'Directive 2008/48/EC is repealed with effect from 20 November 2026', '2026-11-20'),
    '32013R1271': ('32019R0715', 'Article 113', 'Delegated Regulation (EU) No 1271/2013 is repealed with effect from 1 January 2019',
                   '2019-01-01'),
}


def read_repeal(o, t, s):
    """Where the register's stated ends disagree, the repealing act's own words decide. Basis reading."""
    act, art, words, ended = READINGS[o['target']]
    r, tt = text(act)
    if words not in tt:
        return None
    cs = 'ended_after_source' if ended > s else 'ended_on_source_date' if ended == s else 'ended_before_source'
    return ('resolved_at_other_date', cs, ended,
            f"{art} of {act} reads '{words}'. Read in the register's English text ({r['final_url']}) on 2026-12-11. S is {s}.", r['url'])


def main():
    rows = [json.loads(l) for l in open(os.path.join(PILOT, 'rows.jsonl'), encoding='utf-8')]
    metas, texts, out = {}, {}, []
    for o in rows:
        t = metas.setdefault(o['target'], meta(o['target']))
        s_meta, adopted, scall = source_s(o['source'], o['target_number_forms'])
        res, case, ended, why = decide(o, t, s_meta, adopted)
        basis, extra = 'mechanical', []
        if case == 'several_ends_stated' and o['target'] in READINGS:
            got = read_repeal(o, t, source_day(s_meta))
            if got:
                why = f"Mechanical: {why.partition(', and no reading')[0]}. Reading: {got[3]}"
                res, case, ended, basis, extra = got[0], got[1], got[2], 'reading', [got[4]]
        unit = None
        if o['target_unit'] and t['known']:
            if o['target'] not in texts:
                texts[o['target']] = text(o['target'])
            tr, tt = texts[o['target']]
            unit = unit_present(tt, o['target_unit']) if tr['status'] == 200 else None
        out.append({'id': o['id'], 'pilot_set': o['pilot_set'], 'list': o['list'], 'reported_as': o['reported_as'],
                    'source': o['source'], 'source_unit': o['source_unit'], 'target': o['target'], 'target_unit': o['target_unit'],
                    'D': D, 'K': D, 'through_bron': o['resolution'] + '/' + o['case_or_reason'],
                    'register_result': res, 'register_case': case, 'target_ended_on': ended,
                    'target_end_of_validity': ' '.join(t['end_of_validity']), 'target_in_force_flag': ' '.join(t['in_force']),
                    'target_repealed_by': ' '.join(t['repealed_by']), 'target_consolidations': len(t['consolidations']),
                    'source_entry_into_force': ' '.join(s_meta['entry_into_force']), 'words_in_act_as_adopted': adopted,
                    'target_unit_in_act_text': '' if unit is None else unit,
                    'level': 'act' if not o['target_unit'] else 'act; unit read only as a heading in the act text',
                    'basis': basis, 'provenance': MARK, 'explanation': why,
                    'calls': t['calls'] + s_meta['calls'] + [scall] + extra})
    with open(os.path.join(PILOT, 'register-rows.jsonl'), 'w', encoding='utf-8') as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n')
    cols = [c for c in out[0] if c != 'calls']
    with open(os.path.join(PILOT, 'register-results.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(out)
    for x in out:
        print(x['id'], x['target'], x['register_result'], x['register_case'], x['target_ended_on'], x['words_in_act_as_adopted'],
              x['target_unit_in_act_text'])
    print('register', R.stats, 'bron', bron.stats)


if __name__ == '__main__':
    main()
