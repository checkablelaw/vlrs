"""All 879 rows of runs/eu/input.csv, each read straight from the EU's register (Cellar), not through Bron.

    python3 -I -B runs/eu/src/register_run.py      # REGISTER_OFFLINE=1 replays from work/cache/eu/register/ only

Writes runs/eu/results/results.csv, rows.jsonl and summary.json. D = K = 2026-12-11.
The date rule is register_pilot.decide: core 6.5 by analogy, the target act standing in for the unit.
The source as adopted is read in the register's English text, not through Bron as in the pilot.
Carry-over: for each act the register says repealed the target, its articles are searched for the repeal of the
target and for a clause that construes references to it as references to a successor. Basis mechanical.
"""
import collections
import csv
import html
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import register as R  # noqa: E402
from pilot import cites, number_forms  # noqa: E402
from register_pilot import (D, MARK, MONTHS, READINGS, READINGS_FILE, day_after, decide, meta, read_by, reading_act,  # noqa: E402
                            reading_for, source_day, title_day, unit_present)

OUT = os.path.join(R.ROOT, 'runs', 'eu', 'results')
REVIEW = 'Not reviewed. Nine rows compared with Valentin Strach\'s hand check of EU digital law; see COMPARE-HANDCHECK.md.'
CLAUSES_READ = {
    ('32008L0048', '32023L2225'), ('32009R0073', '32013R1307'), ('32013R1271', '32019R0715'),
    ('31999D0468', '32011R0182'), ('31968R0804', '31999R1255'), ('31970R0729', '31999R1258'), ('31982R1766', '31994R0519'),
    ('31983R3420', '31994R0519'), ('31983R0171', '31986R3094'), ('31989R3013', '31998R2467'), ('31992R1766', '32003R1784'),
    ('31976R1418', '31995R3072'), ('31990L0313', '32003L0004'), ('31972R0574', '32009R0987'), ('31999R1258', '32005R1290'),
    ('31999R1254', '32007R1234'), ('31987R4088', '32007R1234'), ('31989L0622', '32001L0037'), ('31992R3760', '32002R2371'),
    ('31989L0398', '32009L0039'), ('32007R1451', '32014R1062'), ('32006D0766', '32019R0626'), ('32004D0210', '32008D0721'),
    ('32009L0039', '32013R0609'), ('32019R0625', '32022R2292'), ('32006R1920', '32023R1322'), ('31968R0805', '31999R1254'),
    ('31993R2186', '32008R0177'), ('31993R2018', '32009R0217'), ('31964L0433', '32004L0041'), ('31977L0099', '32004L0041'),
    ('31994L0065', '32004L0041'), ('31980L0215', '32004L0041'), ('31991L0495', '32004L0041'), ('31990R1715', '31992R2913'),
    ('32009D0371', '32016R0794'), ('31970L0457', '32002L0053'), ('31985L0358', '31996L0023'), ('31986L0469', '31996L0023'),
}
HEAD = re.compile(r'^Article\s+(\d+\s?[a-z]?)$')
ANNEX = re.compile(r'^ANNEX(\s+[IVXLC0-9]+)?$')
CONSTRUED = re.compile(r'\breferences?\b[^.;]{0,300}?\b(?:shall|are to|is to)(?:,[^,.;]{1,40},)?\s+(?:be\s+(?:construed|read|understood|deemed|taken|considered)'
                       r'\b[^.;]{0,160}?\b(?:as|to)\b|constitute\s+references)', re.I)
REPEAL = re.compile(r'\b(?:is|are|shall be|be)\s+(?:hereby\s+)?repealed\b|\brepeals\b', re.I)
OWN = re.compile(r'\breferences?\s+(?:made\s+)?in\s+this\s+(?:Regulation|Directive|Decision)\b'
                 r'|existing laws, regulations and administrative provisions', re.I)
ACT_NO = re.compile(r'(?<![\d/])\d{1,4}/\d{2,4}(?![\d])')
AMENDS = re.compile(r'\b(?:is|are)\s+(?:hereby\s+)?amended\b|\bis\s+deleted\b', re.I)
REPEAL_DAY = re.compile(r'\brepealed\b[^.;]{0,120}?\b(?:with effect from|as from|as of|from|on)\s+(\d{1,2}) (%s) (\d{4})'
                        % '|'.join(MONTHS))
AMENDED_BY = re.compile(r'\bamended by\b[^,]*')


def clause_entry(target, act, art, words, eov):
    """An entry for the readings file from the repeal clause, where the register states one past end and the clause names
    a day of repeal. A clause that names one day, the register's end or later, gives the end. The register's end is the
    last day in force, so a clause that names the day after it agrees and needs no entry. A clause that names an earlier
    day, which a later act may have moved, or several days, leaves the register's end standing and is noted."""
    days = sorted({f'{m[3]}-{MONTHS.index(m[2]) + 1:02d}-{int(m[1]):02d}' for m in REPEAL_DAY.finditer(words or '')})
    if len(eov) != 1 or not days or eov[0] >= D or eov[0].startswith('9999') or days == [day_after(eov[0])]:
        return None
    clause = words.split(' ... ')[-1]
    forms = number_forms(target)
    named = [s for s in re.split(r'(?<=[.;])\s+', clause) if REPEAL_DAY.search(s) and cites(AMENDED_BY.sub('', s), forms)]
    if not named:
        return None
    article = art.split(';')[0]
    if len(days) == 1 and len(named) == 1 and days[0] >= eov[0]:
        return {'act': act, 'end': days[0], 'found_by': 'program', 'parts': [{'article': article, 'words': named[0]}]}
    dated = [s for part in words.split(' ... ') for s in re.split(r'(?<=[.;])\s+', part) if REPEAL_DAY.search(s)]
    return {'act': act, 'days': days, 'found_by': 'program', 'parts': [{'article': article, 'words': ' '.join(dated)}],
            'register_end_stands': True}


def paragraphs(celex):
    """The act's English text from the register as (article, paragraph) pairs; article is None before Article 1."""
    r = R.get(f'http://publications.europa.eu/resource/celex/{celex}', 'application/xhtml+xml, text/html;q=0.9', 'eng')
    if r['status'] != 200:
        return r, []
    t = re.sub(r'(?is)<(script|style)[^>]*>.*?</\1>', ' ', r['text'])
    t = re.sub(r'(?i)<br\s*/?>|</(p|div|tr|td|li|h\d|table)>', '\n', t)
    t = html.unescape(re.sub(r'<[^>]+>', ' ', t))
    out, art = [], None
    for line in t.split('\n'):
        p = re.sub(r'\s+', ' ', line).strip()
        if not p:
            continue
        if HEAD.match(p):
            art = 'Article ' + HEAD.match(p).group(1).replace(' ', '')
            continue
        if ANNEX.match(p) or p.startswith('Done at '):
            art = 'annex' if ANNEX.match(p) else 'end'
            continue
        out.append((art, p))
    return r, out


def names_target(p, forms, in_repeal_article, art):
    """Whether the clause's own words point at the repealed target, not at another act the article also repeals."""
    m = CONSTRUED.search(p)
    if not m:
        return False
    w = m.group(0)
    if re.search(rf'\breferred to in {re.escape(art)}\b(?!\()', w) or (
            in_repeal_article and re.search(r'\breferred to in paragraph \d|\b[Rr]eferences to the (?:Directive|Regulation|Decision)s?\s+shall\b', w)):
        return True
    if cites(w, forms) or cites(p, forms):
        return bool(cites(w, forms) or re.search(r'\brepealed\b|\b(?:that|those|the said)\s', w, re.I))
    if REPEAL.search(p) and ACT_NO.search(p):
        return False
    return bool(re.search(r'\brepealed\b', w, re.I)
                or (in_repeal_article and re.search(r'\b(?:that|those|the said)\s+(?:Directive|Regulation|Decision)s?\b', w)))


def carry_over(target, repealers, texts):
    """(carried_over, repealing act, article, repeal words, carry words, continues to apply, calls)."""
    forms = number_forms(target)
    if not repealers:
        return 'unread', '', '', '', 'The register names no act that repealed the target.', '', []
    found, calls = [], []
    for act in repealers:
        if act not in texts:
            texts[act] = paragraphs(act)
        r, ps = texts[act]
        calls.append(r['url'])
        arts = [(a, p) for a, p in ps if a and a.startswith('Article')]
        rep = [(a, p) for a, p in arts if REPEAL.search(p) and cites(p, forms) and not AMENDS.search(p)]
        if not rep:
            heads = {a: p for a, p in reversed(arts) if REPEAL.search(p) and not AMENDS.search(p)}
            rep = [(a, f'{heads[a]} ... {p}') for a, p in arts if a in heads and cites(p, forms) and not AMENDS.search(p)]
        if not rep and any(cites(p, forms) for a, p in ps if a == 'annex'):
            found.append(('unread', act, '', '', f'{act}: the target is named only in an annex, which may list it as an act that '
                          'amended the repealed one; the pattern does not settle that.', ''))
            continue
        if not rep:
            found.append(('unread', act, '', '', f'{act}: no article found that repeals the target'
                          + ('' if ps else ' (no English text served)') + '.', ''))
            continue
        art = rep[0][0]
        rep_words = rep[0][1]
        same = [p for a, p in arts if a == art]
        clause = [(a, p) for a, p in arts if not OWN.search(p) and names_target(p, forms, a == art, art)]
        cont = any(re.search(r'continue to apply|shall continue to', p, re.I) for p in same)
        if clause:
            found.append(('yes', act, clause[0][0] if clause[0][0] == art else f'{art}; clause in {clause[0][0]}',
                          rep_words, clause[0][1], cont))
        else:
            found.append(('no', act, art, rep_words, '', cont))
    for want in ('yes', 'no', 'unread'):
        hit = [f for f in found if f[0] == want]
        if hit:
            f = hit[0]
            return f[0], f[1], f[2], f[3][:500], f[4][:500], f[5], calls
    return 'unread', '', '', '', '', '', calls


def in_force_on_d(m):
    """The register can state a past end and an open one (9999-12-31) for the same act, as for 2015/2302 and 2011/83.
    An open end with the in-force flag set wins over the past end."""
    eov = [e for e in m['end_of_validity'] if not e.startswith('9999')]
    if '1' in m['in_force'] and len(eov) < len(m['end_of_validity']):
        return True
    return (not eov or max(eov) >= D) and m['in_force'] != ['0']


def unit_kind(ps, forms):
    """Where the target's number first stands in the source as adopted: article before annex before recital."""
    if not ps or not forms:
        return 'unread'
    seen, past_whereas = set(), False
    for a, p in ps:
        if a is None and re.match(r'^Whereas\b', p):
            past_whereas = True
        if cites(p, forms):
            seen.add('recital_only' if a is None and past_whereas else 'title_or_citations' if a is None
                     else 'article' if a.startswith('Article') else 'after_done_at' if a == 'end' else a)
    for k in ('article', 'annex', 'recital_only', 'title_or_citations', 'after_done_at'):
        if k in seen:
            return k
    return 'not_found'


def chain(target, first, metas, texts):
    """Follow the carry-over to the act in force on D, as eu-law-lean's 'covered' does.

    yes: a clause on every link and the last successor has no stated end before D; no: a link without a clause;
    unread: a link not read. The successor is the repealing act whose clause carries the reference.
    """
    steps, co, act, calls = [], first[0], first[1], []
    for _ in range(6):
        steps.append(f'{target} ({co})' + (f' to {act}' if act else ''))
        if co != 'yes':
            return co, ' ; '.join(steps), calls
        m = metas.setdefault(act, meta(act))
        calls += m['calls']
        if not m['known']:
            return 'unread', ' ; '.join(steps + [f'{act} not read in the register']), calls
        if in_force_on_d(m):
            return 'yes', ' ; '.join(steps + [f'{act} in force on D']), calls
        target = act
        co, act, _, _, _, _, c = carry_over(act, m['repealed_by'], texts)
        calls += c
    return 'unread', ' ; '.join(steps + ['chain longer than 6 links']), calls


def main():
    rows = list(csv.DictReader(open(os.path.join(R.ROOT, 'runs', 'eu', 'input.csv'), encoding='utf-8')))
    if len(sys.argv) > 1:
        rows = [r for r in rows if r['id'] in sys.argv[1:]]
    metas, texts, out = {}, {}, []
    clauses = READINGS['clauses'] = {}
    for i, o in enumerate(rows):
        t = metas.setdefault(o['target'], {**meta(o['target']), 'title': title_day(o['target_title'])})
        s = metas.setdefault(o['source'], {**meta(o['source']), 'title': title_day(o['source_title'])})
        if o['source'] not in texts:
            texts[o['source']] = paragraphs(o['source'])
        sr, sps = texts[o['source']]
        forms = number_forms(o['target'])
        adopted = (any(cites(p, forms) for _, p in sps) if sps and forms else None)
        res, case, ended, why = decide(o, t, s, adopted)
        co, act, art, rwords, cwords, cont, ccalls = carry_over(o['target'], t['repealed_by'], texts)
        read = o['target'] in READINGS['ends'] or o['target'] in READINGS['notes']
        if not read and o['target'] not in clauses:
            entry = clause_entry(o['target'], act, art, rwords, t['end_of_validity'])
            if entry:
                clauses[o['target']] = entry
        basis, extra = 'mechanical', []
        ract = reading_act(o['target'])
        if ract:
            if ract not in texts:
                texts[ract] = paragraphs(ract)
            whole = ' '.join(p for _, p in texts[ract][1])
            res, case, ended, basis, why = reading_for(o['target'], res, case, ended, why, source_day(s), lambda q: q in whole)
            extra = [texts[ract][0]['url']] if read else []
        whole, path, chcalls = chain(o['target'], (co, act), metas, texts)
        unit = None
        if o['target_unit'] and t['known']:
            if o['target'] not in texts:
                texts[o['target']] = paragraphs(o['target'])
            tr, tps = texts[o['target']]
            unit = unit_present(' '.join(p if a is None else f'{a} {p}' for a, p in tps), o['target_unit']) if tps else None
        out.append({'id': o['id'], 'list': o['list'], 'reported_as': o['reported_as'], 'checker_status': o['checker_status'],
                    'kind': o['kind'], 'source': o['source'], 'source_unit': o['source_unit'], 'target': o['target'],
                    'target_unit': o['target_unit'], 'eu_law_lean_replacement': o['replacement'], 'D': D, 'K': D,
                    'register_result': res, 'register_case': case, 'target_ended_on': ended,
                    'target_end_of_validity': ' '.join(t['end_of_validity']), 'target_in_force_flag': ' '.join(t['in_force']),
                    'target_repealed_by': ' '.join(t['repealed_by']), 'source_entry_into_force': ' '.join(s['entry_into_force']),
                    'source_in_force_from': '' if case == 'source_date_unknown' else source_day(s) or '', 'words_in_act_as_adopted': '' if adopted is None else adopted,
                    'unit_kind': unit_kind(sps, forms),
                    'spent_amendment': o['checker_status'] == 'spentAmendment',
                    'target_unit_in_act_text': '' if unit is None else unit,
                    'level': 'act; core 6.5 by analogy' + ('; unit read only as a heading' if o['target_unit'] else ''),
                    'basis': basis, 'carried_over': co, 'carried_over_by': act, 'carried_over_article': art,
                    'repeal_words': rwords, 'carry_words': cwords, 'continues_to_apply': cont,
                    'carried_over_basis': 'reading' if (o['target'], act) in CLAUSES_READ else 'mechanical',
                    'chain_carries_to_act_in_force': whole, 'chain': path, 'provenance': MARK, 'explanation': why,
                    'calls': t['calls'] + s['calls'] + [sr['url']] + extra + ccalls + chcalls})
        if basis == 'reading':
            out[-1]['read_by'] = read_by(o['target'])
        if i % 50 == 0:
            print(i, o['id'], R.stats, flush=True)
    os.makedirs(OUT, exist_ok=True)
    suffix = '' if len(sys.argv) == 1 else '-subset'
    with open(os.path.join(OUT, f'rows{suffix}.jsonl'), 'w', encoding='utf-8') as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n')
    cols = [c for c in out[0] if c not in ('calls', 'read_by')]
    with open(os.path.join(OUT, f'results{suffix}.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(out)
    if not suffix:
        count = lambda rs, k: dict(sorted(collections.Counter(str(x[k]) for x in rs).items()))  # noqa: E731
        ended = [x for x in out if x['register_result'] == 'resolved_at_other_date']
        no = [x for x in ended if x['chain_carries_to_act_in_force'] == 'no']
        summary = {'rows': len(out), 'D': D, 'K': D, 'annex': None, 'results': count(out, 'register_result'),
                   'cases': count(out, 'register_case'), 'ended': {
                       'chain_carries_to_act_in_force': count(ended, 'chain_carries_to_act_in_force'),
                       'no_clause_with_spent_amendments': len(no),
                       'no_clause_without_spent_amendments': sum(1 for x in no if not x['spent_amendment']),
                       'unit_kind': count(ended, 'unit_kind'), 'unit_kind_no_clause': count(no, 'unit_kind')},
                   'by_list': {lst: count([x for x in ended if x['list'] == lst], 'chain_carries_to_act_in_force')
                               for lst in sorted({x['list'] for x in out})},
                   'review': REVIEW}
        with open(os.path.join(OUT, 'summary.json'), 'w', encoding='utf-8') as f:
            json.dump(summary, f, ensure_ascii=False, indent=1)
            f.write('\n')
        READINGS['clauses'] = dict(sorted(clauses.items()))
        with open(READINGS_FILE, 'w', encoding='utf-8') as f:
            json.dump(READINGS, f, ensure_ascii=False, indent=1)
            f.write('\n')
    print('register', R.stats)


if __name__ == '__main__':
    main()
