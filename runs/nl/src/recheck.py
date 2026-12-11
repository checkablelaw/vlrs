"""Recheck one tagged reference against the register, on the snapshot date and on the day its source text came into force."""
import datetime
import html
import re

import bron

SNAPSHOT = '2026-12-09'
AS_KNOWN_ON = '2026-12-09'
STRUCTURAL = {'hoofdstuk', 'titeldeel', 'afdeling', 'paragraaf', 'deel', 'boek', 'titel', 'sub-paragraaf', 'subparagraaf'}
NOT_FAULT = {'resolves_on_snapshot', 'undetermined'}


class Notes:
    """Caveats from every Bron answer a row used, kept with the call that carried them."""

    def __init__(self):
        self.items = []

    def add(self, answer, what):
        body = (answer or {}).get('body') or {}
        for c in body.get('caveats') or []:
            item = {'from': what, **c}
            if item not in self.items:
                self.items.append(item)


def _err(ans):
    b = ans.get('body') or {}
    e = b.get('error') or {}
    return e.get('code') or e.get('kind') or ('http_%s' % ans.get('status'))


# ---------- regulations ----------

_reg = {}


def regulation(rid):
    if rid not in _reg:
        meta = bron.get(f'/regulations/{rid}')
        exps = bron.get(f'/regulations/{rid}/expressions', {'limit': 'none'})
        rows = (exps.get('body') or {}).get('data') or []
        live = [e for e in rows if not e.get('withdrawn')]
        live.sort(key=lambda e: (e['in_force']['from'], e['label']))
        _reg[rid] = {
            'status': meta['status'],
            'meta': (meta.get('body') or {}).get('data') or {},
            'error': None if meta['status'] == 200 else _err(meta),
            'expressions': live,
            'unheld': [e['label'] for e in live if not e.get('held')],
            'answer': exps,
        }
    return _reg[rid]


def title_of(rid):
    return regulation(rid)['meta'].get('title') or rid


# ---------- source side ----------

_parts = {}


def source_parts(host):
    if host not in _parts:
        ans = bron.get(f'/regulations/{host}/parts', {'as_of': SNAPSHOT, 'as_known_on': AS_KNOWN_ON, 'limit': 'none', 'raw': '1'})
        _parts[host] = ans
    return _parts[host]


def _site_matches(unit, site):
    kind, _, num = site.partition(' ')
    if kind == 'artikel' and num:
        return unit.get('kind') == 'artikel' and unit.get('number') == num
    if kind == 'enig-artikel':
        return unit.get('kind') == 'enig-artikel'
    if kind == 'bijlage' and num:
        return unit.get('kind') == 'bijlage' and unit.get('number') == num
    return True


def locate_source(host, site, doc, words, occurrence, notes):
    """Find the tag's bytes in the source rendition. Returns a dict with the unit's provenance and the tag's span."""
    ans = source_parts(host)
    notes.add(ans, 'source /parts')
    if ans['status'] != 200:
        return {'error': f'source /parts {host}: {_err(ans)}'}
    data = ans['body']['data']
    exp = data['expression']
    units = [u for u in data['parts'] if u.get('span') and u.get('raw') is not None]
    needle_attr = 'doc="' + html.escape(doc, quote=False) + '"'
    hits = []
    seen = set()
    for u in sorted(units, key=lambda u: (u['span']['start'], -u['span']['end'])):
        raw = u['raw']
        rawb = raw.encode('utf-8')
        start = 0
        while True:
            i = rawb.find(needle_attr.encode(), start)
            if i < 0:
                break
            start = i + 1
            tag_start = rawb.rfind(b'<', 0, i)
            close = re.compile(rb'</(extref|intref)>').search(rawb, i)
            tag_end = close.end() if close else i + len(needle_attr)
            abs_start = u['span']['start'] + tag_start
            if abs_start in seen:
                continue
            seen.add(abs_start)
            inner = rawb[tag_start:tag_end].decode('utf-8', 'replace')
            text = html.unescape(re.sub(r'<[^>]+>', '', inner))
            tag = re.match(rb'<(\w+)', rawb[tag_start:tag_start + 20])
            hits.append({'unit': u, 'start': abs_start, 'end': u['span']['start'] + tag_end, 'text': text,
                         'tag': tag.group(1).decode() if tag else ''})
    cands = [h for h in hits if _site_matches(h['unit'], site)] or hits
    if not cands:
        return {'error': f'source rendition {exp.get("label", "")} holds no tag for this target in any unit', 'expression': exp}
    words_n = ''.join(words.split())
    flat = [(h, ''.join(h['text'].split())) for h in cands]
    # the list's words for some tags stop short of the tag's full text, so a prefix also counts
    same_words = [h for h, t in flat if t == words_n] or [h for h, t in flat if t.startswith(words_n)]
    if not same_words:
        return {'error': f'no tag for this target in the source holds the words {words.strip()!r}', 'expression': exp}
    pick = same_words[min(occurrence, len(same_words) - 1)]
    # innermost unit holding the tag
    holders = [u for u in units if u['span']['start'] <= pick['start'] and pick['end'] <= u['span']['end']]
    holders.sort(key=lambda u: u['span']['end'] - u['span']['start'])
    unit = holders[0] if holders else pick['unit']
    return {
        'expression': exp,
        'unit': unit,
        'span': (pick['start'], pick['end']),
        'tag': pick['tag'],
        'ambiguous': len(same_words) > 1 and occurrence >= len(same_words),
    }


# ---------- target side ----------

_presence = {}


def _node_number(seg, kind):
    m = re.match(r'([A-Za-z\-]+?)(\d.*|[IVXLC].*|[A-Z][a-z].*|[A-Za-z]+)$', seg)
    names = {'hoofdstuk': 'Hoofdstuk', 'titeldeel': 'Titeldeel', 'afdeling': 'Afdeling', 'paragraaf': 'Paragraaf', 'deel': 'Deel', 'boek': 'Boek', 'titel': 'Titel', 'sub-paragraaf': 'Sub-paragraaf', 'subparagraaf': 'Subparagraaf'}
    el = names.get(kind)
    if el and seg.startswith(el):
        return seg[len(el):]
    return m.group(2) if m else seg


def _walk(nodes):
    for n in nodes:
        yield n
        yield from _walk(n.get('children') or [])


def _label_num(n, kind):
    # Bron gives no number to a unit whose heading has a <label> and no <nr>, as the register writes many 'vervallen' markers
    word = {'artikel': 'Artikel ', 'bijlage': 'Bijlage '}[kind]
    label = n.get('label') or ''
    return label[len(word):].strip() if label.startswith(word) else None


def marker_facts(rid, kind, num, day):
    """The day and act a 'vervallen' marker for the unit states, from /parts of the rendition in force on day; or (None, None)."""
    ans = bron.get(f'/regulations/{rid}/parts', {'as_of': day, 'as_known_on': AS_KNOWN_ON, 'limit': 'none'})
    if ans['status'] != 200:
        return None, None
    for p in ans['body']['data'].get('parts') or []:
        if p.get('kind') == kind and p.get('status') == 'vervallen' and (p.get('number') or _label_num(p, kind)) == num:
            return p.get('in_force_from'), p.get('amended_by')
    return None, None


def _contents_nodes(ans):
    """(printed, marked, expression): units the rendition prints, and units it keeps only as a 'repealed' marker."""
    data = (ans.get('body') or {}).get('data') or {}
    printed, marked = [], []
    for n in _walk(data.get('contents') or []):
        kind = n.get('kind')
        if kind == 'artikel':
            key = (kind, n.get('number') or _label_num(n, kind))
        elif kind == 'bijlage':
            key = (kind, n.get('number') or n.get('label', '').partition(' ')[2])
        elif n.get('path'):
            key = (kind, _node_number(n['path'].rstrip('/').split('/')[-1], kind))
        else:
            continue
        (marked if n.get('repealed') else printed).append(key)
    return printed, marked, data.get('expression') or {}


_contents = {}


def contents_on(rid, day):
    key = (rid, day)
    if key not in _contents:
        _contents[key] = bron.get(f'/regulations/{rid}/contents', {'as_of': day, 'as_known_on': AS_KNOWN_ON})
    return _contents[key]


def exists_on_snapshot(rid, kind, num, notes):
    """Direct lookup on the snapshot date. Returns (True|False|None, rendition label, reason)."""
    if kind == 'artikel':
        ans = bron.get(f'/regulations/{rid}/articles', {'as_of': SNAPSHOT, 'as_known_on': AS_KNOWN_ON, 'number': num, 'detail': 'concise'})
    elif kind == 'bijlage':
        ans = bron.get(f'/regulations/{rid}/parts', {'as_of': SNAPSHOT, 'as_known_on': AS_KNOWN_ON, 'kind': 'bijlage', 'number': num})
    else:
        ans = contents_on(rid, SNAPSHOT)
        notes.add(ans, 'target /contents snapshot')
        if ans['status'] != 200:
            return None, None, _err(ans)
        nodes, _, exp = _contents_nodes(ans)
        return (kind, num) in nodes, exp.get('label'), None
    notes.add(ans, f'target snapshot {kind}')
    if ans['status'] == 200:
        return True, ans['body']['data']['expression']['label'], None
    code = _err(ans)
    if code in ('article_not_found', 'part_not_found', 'unit_not_found', 'not_found'):
        return False, None, code
    msg = ((ans.get('body') or {}).get('error') or {}).get('message', '')
    m = re.search(r'rendition (\S+)', msg)
    if ans['status'] == 404 and 'no ' in msg and m:
        return False, m.group(1), code
    return None, None, f'{code}: {msg[:120]}'


def presence(rid, kind, num):
    """Every stretch of the register's renditions in which the unit is printed or absent, oldest first."""
    key = (rid, kind, num)
    if key in _presence:
        return _presence[key]
    notes = Notes()
    reg = regulation(rid)
    out = {'entries': [], 'complete': True, 'method': None, 'notes': notes, 'error': None}
    if reg['error']:
        out['error'] = f'target regulation: {reg["error"]}'
        out['complete'] = False
        _presence[key] = out
        return out
    if kind in ('artikel', 'bijlage'):
        params = {'as_known_on': AS_KNOWN_ON}
        if kind == 'bijlage':
            params['kind'] = 'bijlage'
        ans = bron.get(f'/regulations/{rid}/articles/{_path_num(num)}/history', params)
        notes.add(ans, 'target history')
        out['method'] = 'history'
        if ans['status'] == 200:
            for art in ans['body']['data'].get('articles') or []:
                for e in art.get('entries') or []:
                    # history follows the unit's stam_id across renumbering, so a 'text' entry may print another number
                    state = e['state']
                    if state == 'text' and e.get('status') == 'vervallen':
                        state = 'ended_marker'
                    elif state == 'text' and e.get('number') != num:
                        state = 'renumbered'
                    out['entries'].append({
                        'state': state,
                        'number': e.get('number'),
                        'from': e['in_force'].get('from'),
                        'until': e['in_force'].get('until'),
                        'first': e['renditions']['first'],
                        'last': e['renditions']['last'],
                        'text_in_force_from': e.get('text_in_force_from'),
                        'amended_by': e.get('amended_by'),
                        'ended_by': e.get('amended_by') if state == 'ended_marker' else None,
                    })
        elif _err(ans) != 'article_not_found':
            out['error'] = f'history: {_err(ans)}'
            out['complete'] = False
        kinds = {c.get('kind') for c in (ans.get('body') or {}).get('caveats') or []}
        if kinds & {'renditions_not_held', 'renditions_unread', 'read_for_articles'} or reg['unheld']:
            out['complete'] = False
        # an empty history is no not-found: with articles_not_compared Bron built no history at all.
        # article_not_found is no not-found either: Bron's article index misses a unit whose heading has no <nr>
        if (ans['status'] == 200 and (not ans['body']['data'].get('articles') or 'articles_not_compared' in kinds)) \
                or _err(ans) == 'article_not_found':
            out['entries'] = []
            out['method'] = None
    if not out['method']:
        out['method'] = 'contents of every rendition shown on K'
        prev = None
        for e in reg['expressions']:
            if not shown_on_k(e):
                continue
            ans = contents_on(rid, e['in_force']['from'])
            notes.add(ans, 'target /contents per rendition')
            if ans['status'] != 200:
                out['complete'] = False
                continue
            nodes, marked, exp = _contents_nodes(ans)
            if exp.get('label') != e['label']:
                continue
            state = 'text' if (kind, num) in nodes else 'ended_marker' if (kind, num) in marked else 'absent'
            if prev and prev['state'] == state and prev['until'] and _next_day(prev['until']) >= e['in_force']['from']:
                prev['last'] = e['label']
                prev['until'] = e['in_force'].get('until')
            else:
                prev = {'state': state, 'from': e['in_force']['from'], 'until': e['in_force'].get('until'), 'first': e['label'], 'last': e['label'],
                        'text_in_force_from': None, 'amended_by': None, 'ended_by': None, 'number': num}
                if state == 'ended_marker':
                    prev['text_in_force_from'], prev['ended_by'] = marker_facts(rid, kind, num, e['in_force']['from'])
                out['entries'].append(prev)
    out['entries'].sort(key=lambda x: (x['from'] or '', x['first']))
    _presence[key] = out
    return out


def _next_day(day):
    return (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()


def shown_on_k(e):
    shown = e.get('as_known') or {}
    return (shown.get('from') or '') <= AS_KNOWN_ON and (not shown.get('until') or AS_KNOWN_ON <= shown['until'])


def _path_num(num):
    return num.replace('/', '%2F').replace(' ', '%20')


def near_targets(rid, kind, num):
    """Units on the snapshot date whose designation differs from the cited one only in letter case or in kind."""
    ans = contents_on(rid, SNAPSHOT)
    if ans['status'] != 200:
        return []
    nodes, _, _ = _contents_nodes(ans)
    out = []
    for k, n in nodes:
        if n is None:
            continue
        if k == kind and n != num and n.lower() == num.lower():
            out.append((k, n, 'letter case'))
        elif k != kind and n == num and k != 'artikel' and kind != 'artikel':
            out.append((k, n, 'kind'))
    return out


def broken_by_candidates(rid, kind, num, last_entry, first_missing):
    """The act that ended the unit where the register states it on a vervallen placeholder; else the acts whose texts commenced that day."""
    params = {'from': last_entry['from'], 'to': first_missing['from'], 'as_known_on': AS_KNOWN_ON}
    if kind in ('artikel', 'bijlage'):
        p = dict(params, article=num)
        if kind == 'bijlage':
            p['kind'] = 'bijlage'
        ans = bron.get(f'/regulations/{rid}/changes', p)
        if ans['status'] == 200:
            for a in ans['body']['data'].get('articles') or []:
                to = a.get('to') or {}
                if to.get('amended_by') and to.get('status') == 'vervallen':
                    return [to['amended_by']], 'stated', f'broken_by: stated by the register on the vervallen unit in {first_missing["first"]}'
    if first_missing.get('ended_by'):
        return [first_missing['ended_by']], 'stated', f'broken_by: stated by the register on the vervallen unit in {first_missing["first"]}'
    ans = bron.get(f'/regulations/{rid}/changes', params)
    if ans['status'] != 200:
        return [], '', f'broken_by: none, /changes answered {_err(ans)}'
    acts = []
    for a in ans['body']['data'].get('articles') or []:
        to = a.get('to') or {}
        if to.get('in_force_from') == first_missing['from'] and to.get('amended_by') and to['amended_by'] not in acts:
            acts.append(to['amended_by'])
    if not acts:
        return [], '', f'broken_by: none, no unit of {first_missing["first"]} names an act commencing on {first_missing["from"]}'
    return acts, 'inferred', f'broken_by: candidates inferred from commencement on that day ({first_missing["from"]}); the register does not state which act ended the unit'


# ---------- one reference ----------

def check(ref):
    """ref: dict with host, site, doc, words, occurrence, target_rid, target_kind, target_num."""
    notes = Notes()
    row = {'source_rendition': '', 'source_in_force_from': '', 'source_amended_by': '', 'source_fingerprint': '',
           'source_predates_coverage': '', 'target_last_rendition': '', 'target_first_missing_rendition': '', 'broken_by': ''}
    why = []
    std = {'source': None, 'snap': None, 'notes': notes}
    row['_std'] = std

    src = locate_source(ref['host'], ref['site'], ref['doc'], ref['words'], ref['occurrence'], notes)
    if src.get('expression'):
        row['source_rendition'] = src['expression'].get('label', '')
        row['source_fingerprint'] = 'sha256:' + src['expression']['blob'] if src['expression'].get('blob') else ''
    if src.get('error') and not src.get('unit'):
        why.append(src['error'])
    else:
        u = src['unit']
        s_from_rendition = not u.get('in_force_from')
        row['source_in_force_from'] = u.get('in_force_from') or src['expression']['in_force']['from']
        row['source_amended_by'] = u.get('amended_by') or ''
        std['source'] = {'expression': src['expression'], 'unit': u, 'ref_span': src['span'], 'tag': src['tag'],
                         'S_from_rendition': s_from_rendition}
        if src.get('ambiguous'):
            why.append('several identical tags in the source unit; the occurrence index was out of range, last one taken')

    rid, kind, num = ref['target_rid'], ref['target_kind'], ref['target_num']
    snap, snap_label, snap_reason = exists_on_snapshot(rid, kind, num, notes)
    std['snap'] = (snap, snap_label, snap_reason)
    if snap is True:
        return _done(row, 'resolves_on_snapshot', notes, why + [f'the register prints {kind} {num} in {rid} rendition {snap_label} on {SNAPSHOT}'])
    if snap is None:
        return _done(row, 'undetermined', notes, why + [f'snapshot lookup failed: {snap_reason}'])

    pres = presence(rid, kind, num)
    for c in pres['notes'].items:
        if c not in notes.items:
            notes.items.append(c)
    if pres['error']:
        return _done(row, 'undetermined', notes, why + [pres['error']])
    texts = [e for e in pres['entries'] if e['state'] == 'text']
    reg = regulation(rid)
    cov = reg['expressions'][0]['in_force']['from'] if reg['expressions'] else ''
    d = row['source_in_force_from']
    if d and cov:
        row['source_predates_coverage'] = 'true' if d < cov else 'false'

    if not texts:
        if not pres['complete']:
            return _done(row, 'undetermined', notes, why + [f'{kind} {num} is in no held rendition of {rid}, and not every rendition is held or read ({len(reg["unheld"])} not held)'])
        msg = [f'no rendition of {rid} the register holds prints {kind} {num} ({len(reg["expressions"])} renditions, from {cov}; method: {pres["method"]})']
        if any(e['state'] == 'ended_marker' for e in pres['entries']):
            return _done(row, 'ended_before_coverage', notes, why + msg)
        if d and cov and d < cov:
            msg.append(f'the source text is in force from {d}, before the first held rendition of the target ({cov}); a removal before {cov} cannot be ruled out')
        near = near_targets(rid, kind, num)
        if near:
            k, n, how = near[0]
            msg.append(f'candidate target, matched by a program and not read by a person: the register prints {k} {n} on {SNAPSHOT}, which differs from the cited {kind} {num} only in {how}')
        return _done(row, 'dangling_on_every_held_date', notes, why + msg)

    if not d:
        return _done(row, 'undetermined', notes, why + [f'{kind} {num} is printed in renditions {texts[0]["first"]} to {texts[-1]["last"]} of {rid}; the source unit or its in-force date was not found'])

    last = texts[-1]
    later = [e for e in pres['entries'] if e['from'] and e['from'] > last['from'] and e['state'] != 'text']
    first_missing = later[0] if later else None
    row['target_last_rendition'] = last['last']
    row['target_first_missing_rendition'] = first_missing['first'] if first_missing else ''

    def covering(day):
        hits = [e for e in pres['entries'] if e['from'] and e['from'] <= day and (not e['until'] or day <= e['until'])]
        hits.sort(key=lambda e: e['state'] != 'text')
        return hits[0] if hits else None

    moved = ''
    if first_missing and first_missing['state'] == 'renumbered':
        moved = f'the same unit of the register (one stam_id) is printed as {kind} {first_missing["number"] or "without a number"} from {first_missing["first"]}'

    at_d = covering(d)
    existed = None
    basis_note = ''
    if at_d is not None:
        existed = at_d['state'] == 'text'
        basis_note = f'on {d} the target rendition {at_d["first"]}..{at_d["last"]} has it {"printed" if existed else at_d["state"]}'
    elif cov and d < cov:
        first = pres['entries'][0]
        if first['state'] == 'text' and first.get('text_in_force_from') and first['text_in_force_from'] <= d:
            existed = True
            basis_note = f'{d} is before the first held rendition ({cov}); the register states that the text of {kind} {num} in {first["first"]} is in force from {first["text_in_force_from"]}'
        else:
            return _done(row, 'undetermined', notes, why + [f'the source text is in force from {d}, before the first held rendition of {rid} ({cov}); {kind} {num} is printed in {texts[0]["first"]} to {last["last"]} and the register does not say whether it existed on {d}'])

    if existed:
        # the cited text ends with the printed run that holds d, though the number may be printed again later
        last = at_d or texts[0]
        for e in sorted(texts, key=lambda e: e['from']):
            if e['from'] > last['from'] and last['until'] and e['from'] <= _next_day(last['until']):
                last = e
        later = [e for e in pres['entries'] if e['from'] and e['from'] > last['from'] and e['state'] != 'text']
        first_missing = later[0] if later else None
        row['target_last_rendition'] = last['last']
        row['target_first_missing_rendition'] = first_missing['first'] if first_missing else ''
        moved = ''
        if first_missing and first_missing['state'] == 'renumbered':
            moved = f'the same unit of the register (one stam_id) is printed as {kind} {first_missing["number"] or "without a number"} from {first_missing["first"]}'
        if first_missing:
            acts, _, how = broken_by_candidates(rid, kind, num, last, first_missing)
            row['broken_by'] = ';'.join(acts)
            return _done(row, 'resolved_at_other_date', notes, why + [basis_note, f'last printed in {last["last"]}, absent from {first_missing["first"]}', moved, how, f'the source unit text has not changed since {d}'])
        return _done(row, 'undetermined', notes, why + [basis_note, 'printed then but no later absent rendition found, while the snapshot lookup says absent'])
    if texts and texts[-1]['until'] and texts[-1]['until'] < d:
        acts, _, how = broken_by_candidates(rid, kind, num, last, first_missing) if first_missing else ([], '', '')
        row['broken_by'] = ';'.join(acts)
        return _done(row, 'removed_before_source', notes, why + [basis_note, f'{kind} {num} was last printed in {last["last"]} (in force until {last["until"]}); the source text came into force later, on {d}', moved, how])
    return _done(row, 'undetermined', notes, why + [basis_note, f'{kind} {num} printed in {texts[0]["first"]} to {last["last"]}; pattern not covered by the four outcomes'])


KIND = {'resolves_on_snapshot': '', 'undetermined': '', 'resolved_at_other_date': 'refToInactive',
        'dangling_on_every_held_date': 'danglingRef', 'removed_before_source': 'refToInactive',
        'ended_before_coverage': 'refToInactive'}


def _done(row, outcome, notes, why):
    row['outcome'] = outcome
    row['kind'] = KIND[outcome]
    row['family'] = '' if outcome in NOT_FAULT else 'reference'
    row['basis'] = 'mechanical'
    row['explanation'] = '. '.join(w for w in why if w)
    return row
