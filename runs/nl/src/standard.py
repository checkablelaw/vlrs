"""The standard's columns for one checked reference (packages/steddle/standard, core 0.1.0-beta.1).

The resolution follows core 6.5 literally, from P, S, C and D, independent of recheck.py's outcome, so the two rules can be compared row by row.
"""
import datetime
import re

import future
import publisher
import recheck

STANDARD = '0.1.0-beta.1'
REGISTER = 'bwb'
JURISDICTION = 'nl'
NOT_AUTHENTIC = {'kind': 'not_authentic', 'authentic_in': ['Staatsblad', 'Staatscourant', 'Tractatenblad']}
FAULT = {'dangling': 'danglingRef', 'resolved_at_other_date': 'refToInactive'}
ENDED = ('ended_after_source', 'ended_on_source_date', 'ended_before_source')
RUN_DAY = datetime.date.today().isoformat()


def _after(day):
    return (datetime.date.fromisoformat(day) + datetime.timedelta(days=1)).isoformat()


def printed(pres):
    """P: the in-force windows of renditions that print the unit, merged where they touch."""
    out = []
    wins = [(e['from'], e['until']) for e in pres['entries'] if e['state'] == 'text' and e['from']]
    for f, u in sorted(wins, key=lambda w: (w[0], w[1] or '9999-12-31')):
        if out and (out[-1][1] is None or _after(out[-1][1]) >= f):
            if out[-1][1] is not None and (u is None or u > out[-1][1]):
                out[-1][1] = u
        else:
            out.append([f, u])
    return out


def holds(P, day):
    return any(f <= day and (u is None or day <= u) for f, u in P)


def coverage(rid):
    reg = recheck.regulation(rid)
    held = [e for e in reg['expressions'] if e.get('held')]
    return {
        'from': min(e['in_force']['from'] for e in held) if held else None,
        'held': len(held),
        'named': reg['meta'].get('expression_count', len(reg['expressions'])),
    }


def _before(day):
    return (datetime.date.fromisoformat(day) - datetime.timedelta(days=1)).isoformat()


def gaps(rid):
    """In-force days between held renditions that no rendition shown on K covers, each with the renditions not shown on K that do."""
    reg = recheck.regulation(rid)
    shown = sorted((e for e in reg['expressions'] if recheck.shown_on_k(e)), key=lambda e: e['in_force']['from'])
    out = []
    for a, b in zip(shown, shown[1:]):
        end = a['in_force'].get('until')
        if end and _after(end) < b['in_force']['from']:
            f, u = _after(end), _before(b['in_force']['from'])
            hidden = [e for e in reg['expressions'] if not recheck.shown_on_k(e)
                      and e['in_force']['from'] <= u and (not e['in_force'].get('until') or e['in_force']['until'] >= f)]
            out.append({'from': f, 'until': u, 'hidden': hidden})
    return out


def _in_gap(rid, day):
    return next((g for g in gaps(rid) if g['from'] <= day <= g['until']), None)


def marker_of(rid, kind, num, pres):
    """The earliest held rendition that keeps the unit only as a 'vervallen' marker, with the day and act the marker gives."""
    marks = [e for e in pres['entries'] if e['state'] == 'ended_marker']
    if not marks:
        return None
    m = marks[0]
    day, act = m.get('text_in_force_from'), m.get('ended_by')
    if not day and kind == 'artikel':
        ans = recheck.bron.get(f'/regulations/{rid}/articles', {'rendition': m['first'], 'number': num})
        arts = ((ans.get('body') or {}).get('data') or {}).get('articles') or []
        if ans['status'] == 200 and arts and arts[0].get('status') == 'vervallen':
            day, act = arts[0].get('in_force_from'), arts[0].get('amended_by')
    return {'rendition': m['first'], 'day': day, 'act': act}


def prints_in(rid, kind, num, label):
    """Whether one rendition, named by label whatever its windows, prints the unit."""
    if kind != 'artikel':
        return f'not read for {kind} {num}'
    ans = recheck.bron.get(f'/regulations/{rid}/articles', {'rendition': label, 'number': num})
    if ans['status'] == 200:
        arts = ans['body']['data'].get('articles') or []
        status = arts[0].get('status') if arts else None
        return f'which prints artikel {num}' if status != 'vervallen' else f'which keeps artikel {num} as a vervallen marker'
    return f'which does not print artikel {num} ({recheck._err(ans)})'


def number_in_words(words, num):
    tokens = {t.lower() for t in re.findall(r'[0-9A-Za-z.:]+', words)} | {t.lower().rstrip('.') for t in re.findall(r'[0-9A-Za-z.:]+', words)}
    return num.lower() in tokens


def _because(code):
    code = code or ''
    if 'regulation_not_found' in code:
        return 'target_regulation_unknown'
    if 'invalid_regulation_id' in code:
        return 'target_regulation_unread'
    if any(k in code for k in ('too_large', 'unreadable', 'not_reconstructed', 'not_held', 'unread')):
        return 'renditions_unread'
    return None


def caveats(bron_items, extra):
    """Bron's caveats mapped onto the closed list of core 7.2. Kinds outside it are returned apart."""
    out, outside = [], []

    def add(c):
        if c not in out:
            out.append(c)

    for c in bron_items:
        k = c.get('kind')
        if k == 'upstream_hash_differs':
            add({'kind': 'publisher_hash_differs', 'algorithm': 'sha512'})
        elif k == 'upstream_hash_absent':
            add({'kind': 'publisher_hash_absent'})
        elif k == 'upstream_hash_rewritten':
            add({'kind': 'publisher_hash_rewritten', 'algorithm': 'sha512'})
        elif k == 'withdrawn_renditions':
            w = next((x for x in out if x['kind'] == 'withdrawn_passed_over'), None)
            if w is None:
                add({'kind': 'withdrawn_passed_over', 'renditions': []})
                w = out[-1]
            w['renditions'] = sorted(set(w['renditions']) | set(c.get('excluded', [])))
        elif k == 'ambiguous_rendition':
            add({'kind': 'several_renditions', 'chosen': c.get('chosen'), 'passed_over': c.get('discarded', [])})
        elif k == 'no_zicht_window':
            add({'kind': 'no_shown_window', 'rendition': c.get('rendition', '')})
        elif k == 'retroactive':
            add({'kind': 'retroactive', 'in_force_from': c.get('in_force_from'), 'shown_from': c.get('first_visible')})
        elif k == 'superseded_knowledge':
            add({'kind': 'knowledge_revised', 'shown_until': c.get('shown_until', c.get('until', ''))})
        elif k == 'not_commenced':
            add({'kind': 'not_commenced', 'units': c.get('articles', c.get('units', []))})
        elif k in ('renditions_not_held', 'renditions_unread', 'read_for_articles'):
            add({'kind': 'renditions_unread', 'renditions': c.get('renditions', c.get('labels', []))})
        elif k == 'truncated':
            add({'kind': 'truncated', 'window': c.get('window')})
        elif k not in outside:
            outside.append(k)
    for c in extra:
        add(c)
    return out, outside


def annotate(ref, row):
    """Add the core's columns to a row from recheck.check(). Returns the reference of core 6 for references.jsonl."""
    std = row.pop('_std')
    rid, kind, num = ref['target_rid'], ref['target_kind'], ref['target_num']
    src = std['source']
    snap, snap_label, snap_reason = std['snap']
    S = row['source_in_force_from'] or None
    D = recheck.SNAPSHOT
    reg = recheck.regulation(rid)
    extra = [NOT_AUTHENTIC]
    if reg['answer'].get('fetched_at', '')[:10] > recheck.AS_KNOWN_ON:
        extra.append({'kind': 'windows_as_stated_now', 'manifest_read_on': reg['answer']['fetched_at'][:10]})
    if src and src['S_from_rendition']:
        extra.append({'kind': 'source_date_from_rendition'})

    res = {'resolution': None, 'case': None, 'because': None, 'P': [], 'cov': None, 'pres': None,
           'last': None, 'ended_on': None, 'held': None, 'broken_by': [], 'broken_by_basis': None, 'note': ''}
    if reg['error']:
        res['resolution'], res['because'] = 'undetermined', _because(f'target regulation: {reg["error"]}') or None
        res['note'] = reg['error']
    else:
        pres = recheck.presence(rid, kind, num)
        res['pres'] = pres
        for c in pres['notes'].items:
            if c not in std['notes'].items:
                std['notes'].items.append(c)
        P = printed(pres)
        C = coverage(rid)
        res['P'], res['cov'] = P, C
        ambiguous = any(c.get('kind') == 'ambiguous_article' for c in std['notes'].items)
        if snap is True and (holds(P, D) or pres['error']):
            res['resolution'] = 'resolved'
        elif snap is True:
            res['resolution'], res['note'] = 'undetermined', f'the snapshot lookup prints the unit and P does not hold {D}'
        elif snap is None:
            res['resolution'], res['because'], res['note'] = 'undetermined', _because(snap_reason), snap_reason
        elif pres['error']:
            res['resolution'], res['because'], res['note'] = 'undetermined', _because(pres['error']), pres['error']
        elif ambiguous:
            res['resolution'], res['because'] = 'undetermined', 'unit_ambiguous'
        elif not pres['complete']:
            res['resolution'], res['because'] = 'undetermined', 'renditions_unread'
        elif P and C['from'] and D < C['from']:
            res['resolution'], res['because'] = 'undetermined', 'date_before_coverage'
        elif P and S and C['from'] and S < C['from']:
            res['resolution'], res['because'] = 'undetermined', 'source_before_coverage'
        elif not P and marker_of(rid, kind, num, pres):
            m = marker_of(rid, kind, num, pres)
            res['resolution'], res['case'] = 'resolved_at_other_date', 'ended_before_coverage'
            res['marker'], res['ended_on'] = m['rendition'], m['day']
            if m['act']:
                res['broken_by'], res['broken_by_basis'] = [m['act']], 'stated'
        elif not P:
            res['resolution'] = 'dangling'
        elif holds(P, D):
            res['resolution'], res['note'] = 'undetermined', f'P holds {D} and the snapshot lookup found no unit'
        elif not S:
            res['resolution'], res['because'] = 'undetermined', 'source_outside_units'
        else:
            res['resolution'] = 'resolved_at_other_date'
            if holds(P, S):
                res['case'] = 'ended_after_source'
            elif all(u is not None and u < S for _, u in P):
                res['case'] = 'ended_on_source_date' if _after(max(u for _, u in P)) == S else 'ended_before_source'
            else:
                res['case'] = 'printed_after_source'
        if C['from'] and S and S < C['from'] and res['resolution'] in ('dangling', 'undetermined'):
            extra.append({'kind': 'source_before_coverage', 'coverage_from': C['from']})
        if res['resolution'] == 'dangling':
            res['future'] = future.prints(rid, kind, num)
            if res['future']:
                extra.append({'kind': 'printed_in_future_text', 'from': res['future']['from'], 'url': res['future']['url']})
        texts = [e for e in pres['entries'] if e['state'] == 'text']
        cited = None
        if P and res['resolution'] in ('resolved', 'resolved_at_other_date'):
            # a number can be printed again later with a new text; the cited text ends with the window that holds S
            w = next(x for x in P if holds([x], S)) if res['case'] == 'ended_after_source' else P[-1]
            cited = max((e for e in texts if e['from'] and (w[1] is None or e['from'] <= w[1])), key=lambda e: e['from'])
            res['last'] = cited['last']
            if w[1] and res['case'] in ENDED:
                res['ended_on'] = _after(w[1])
            if S:
                for f, u in P:
                    if u is None or u >= S:
                        res['held'] = (max(f, S), u)
                        break
        if res['case'] in ENDED:
            last = cited
            later = [e for e in pres['entries'] if e['from'] and e['from'] > last['from'] and e['state'] != 'text']
            if later:
                acts, basis, how = recheck.broken_by_candidates(rid, kind, num, last, later[0])
                res['broken_by'], res['broken_by_basis'] = acts, (basis or None)
                if basis == 'inferred':
                    extra.append({'kind': 'act_inferred', 'acts': acts})
        if any(e['state'] == 'text' and e.get('status') == 'nogniet' for e in pres['entries']):
            extra.append({'kind': 'not_commenced', 'units': [f'{kind} {num}']})
        if res['because'] == 'source_before_coverage' and texts:
            res['text_day'] = texts[0].get('text_in_force_from')
        if P and P[-1][1]:
            res['gap'] = _in_gap(rid, _after(P[-1][1]))
        if S:
            res['s_gap'] = _in_gap(rid, S)

    cav, outside = caveats(std['notes'].items, extra)
    r = res['resolution']
    row['register'], row['jurisdiction'], row['standard'], row['asserted'] = REGISTER, JURISDICTION, STANDARD, 'register'
    row['resolution'] = r
    row['resolution_case'] = res['case'] or ''
    row['undetermined_because'] = res['because'] or ''
    row['coverage_from'] = (res['cov'] or {}).get('from') or ''
    row['target_regulation'], row['target_unit'] = rid, f'{kind} {num}'
    row['target_last_rendition'] = res['last'] or ''
    row['target_marker_rendition'] = res.get('marker') or ''
    row['target_ended_on'] = res['ended_on'] or ''
    row['held_from'] = res['held'][0] if res['held'] else ''
    row['held_until'] = (res['held'][1] or '') if res['held'] else ''
    row['broken_by'] = res['broken_by']
    row['broken_by_basis'] = res['broken_by_basis'] or ''
    row['caveats'] = cav
    row['bron_caveats'] = std['notes'].items
    row['source_regulation'] = ref['host']
    if src:
        u = src['unit']
        row['source_unit'] = f"{u['kind']} {u['number']}" if u.get('number') else f"{u['kind']} {u['position']}"
        row['source_span_start'], row['source_span_end'] = u['span']['start'], u['span']['end']
        row['reference_span_start'], row['reference_span_end'] = src['ref_span']
    if r in FAULT:
        row['family'], row['kind'] = 'reference', FAULT[r]
    else:
        row['family'], row['kind'], row['basis'] = '', '', 'mechanical'
    if outside:
        row['explanation'] += '. Limits outside core 7.2, from Bron: ' + ', '.join(outside)
    markers = [e for e in (res['pres'] or {}).get('entries', []) if e['state'] == 'ended_marker']
    row['target_marker_only'] = 'true' if markers and not res['P'] else 'false'
    if res['case'] == 'ended_before_coverage':
        m = markers[0]
        act = f' and names {res["broken_by"][0]} as the act that ended it' if res['broken_by'] else '; the marker names no act'
        day = f'ended on {res["ended_on"]}' if res['ended_on'] else 'ended, on a day not read'
        row['explanation'] += (f'. No held rendition prints {kind} {num}; renditions {m["first"]} to {m["last"]} keep it as a vervallen marker,'
                               f' which states that it {day}{act} (core 6.5, ended_before_coverage)')
    row['target_text_in_force_from'] = res.get('text_day') or ''
    gap = res.get('gap')
    row['known_on_gap_from'], row['known_on_gap_until'] = (gap['from'], gap['until']) if gap else ('', '')
    row['target_ended_on_depends_on_k'] = 'true' if gap and row['target_ended_on'] else 'false'
    if gap:
        hid = '; '.join(f"{e['label']} (in force {e['in_force']['from']} to {e['in_force'].get('until', 'open')}, shown {e['as_known'].get('from')} to {e['as_known'].get('until', 'open')}, {prints_in(rid, kind, num, e['label'])})" for e in gap['hidden'])
        row['explanation'] += (f'. Known-on gap: as known on {recheck.AS_KNOWN_ON} no rendition of {rid} is in force from {gap["from"]} to {gap["until"]}'
                               + (f'; the register showed for those days, and no longer shows, {hid}' if hid else '')
                               + f'. The end of P, and so target_ended_on, depends on K')
    if res.get('s_gap'):
        row['explanation'] += f'. S ({S}) falls in a known-on gap of {rid}: as known on {recheck.AS_KNOWN_ON} no rendition is in force from {res["s_gap"]["from"]} to {res["s_gap"]["until"]}'
    if res['case'] == 'ended_on_source_date':
        row['explanation'] += f'. The target ended on {S}, the day the source text came into force: P ends the day before S'
    if res.get('future'):
        f = res['future']
        row['explanation'] += (f'. wetten.overheid.nl shows a future text from {f["from"]} that prints {kind} {num} ({f["url"]}, read {f["retrieved"]}).'
                               ' Neither the publisher\'s repository nor Bron holds that text, so P does not hold it')
    row['marker_on_d_ended_on'] = ''
    if res['ended_on'] and res['case'] in ENDED:
        day, act = recheck.marker_facts(rid, kind, num, D)
        if day and day != res['ended_on']:
            row['marker_on_d_ended_on'] = day
            row['explanation'] += (f'. The rendition on {D} keeps {kind} {num} as a vervallen marker that states {day}' + (f' and {act}' if act else '')
                                   + f', not {res["ended_on"]}: the register restated the marker; target_ended_on is the day after P ends')
    if res['because'] == 'target_regulation_unread':
        m = publisher.manifest(rid)
        if m:
            rs = m['renditions'].values()
            shown = [x for x in rs if (x['shown_from'] or '') <= recheck.AS_KNOWN_ON and (not x['shown_until'] or recheck.AS_KNOWN_ON <= x['shown_until'])]
            row['explanation'] += (f'. The publisher\'s manifest of {rid} (read {m["retrieved"]}) names {len(m["renditions"])} renditions from'
                                   f' {min(x["in_force_from"] for x in rs)}, {len(shown)} of them shown on {recheck.AS_KNOWN_ON}; Bron refuses the identifier')
    row['tag_number_in_words'] = number_in_words(ref['words'], num)
    if not row['tag_number_in_words']:
        row['explanation'] += (f'. The tag\'s words do not contain the number {num}: the publisher\'s tag (doc {ref["doc"]}) names {kind} {num},'
                               ' and the words may cite another unit')
    if res['note'] and r == 'undetermined':
        row['explanation'] += f'. Core 6.5: {res["note"]}'
    row['rule_agrees'] = agrees(row['outcome'], r, res['case'])
    return reference(ref, row, src, res, cav, snap_label)


OURS = {'resolves_on_snapshot': ('resolved', None), 'dangling_on_every_held_date': ('dangling', None),
        'resolved_at_other_date': ('resolved_at_other_date', 'ended_after_source'),
        'removed_before_source': ('resolved_at_other_date', 'ended_before_source'), 'undetermined': ('undetermined', None),
        'ended_before_coverage': ('resolved_at_other_date', 'ended_before_coverage')}


def agrees(outcome, resolution, case):
    want = OURS[outcome]
    if case == 'ended_on_source_date':
        case = 'ended_before_source'
    return 'true' if want == (resolution, case if resolution == 'resolved_at_other_date' else None) else 'false'


def _window(f, u):
    return {'from': f, **({'until': u} if u else {})}


def reference(ref, row, src, res, cav, snap_label):
    """A reference of core 6 for results/references.jsonl."""
    out = {}
    if src:
        u, exp = src['unit'], src['expression']
        unit = {'kind': u['kind'], **({'number': u['number']} if u.get('number') else {'position': u['position']})}
        out['source'] = {'register': REGISTER, 'jurisdiction': JURISDICTION, 'regulation': ref['host'], 'rendition': exp['label'],
                         'unit': unit, 'fingerprint': 'sha256:' + exp['blob'], 'span': dict(u['span']),
                         'in_force': _window(exp['in_force']['from'], exp['in_force'].get('until')),
                         'as_of': recheck.SNAPSHOT, 'as_known_on': recheck.AS_KNOWN_ON, 'basis': 'mechanical'}
        out['reference_span'] = {'start': src['ref_span'][0], 'end': src['ref_span'][1]}
    out['target'] = {'register': REGISTER, 'regulation': ref['target_rid'],
                     'unit': {'kind': ref['target_kind'], 'number': ref['target_num']}, 'identifier': ref['doc']}
    if src and src.get('tag'):
        out['kind'] = src['tag']
    out['asserted'] = 'register'
    out['tag_check'] = {'number_in_words': row['tag_number_in_words'], 'basis': 'mechanical', 'on': RUN_DAY}
    rs = {'result': res['resolution'], 'as_of': recheck.SNAPSHOT, 'as_known_on': recheck.AS_KNOWN_ON}
    if row['source_in_force_from']:
        rs['source_in_force_from'] = row['source_in_force_from']
    if res['cov'] and res['cov']['from']:
        rs['coverage'] = res['cov']
    rs['printed'] = [_window(f, u) for f, u in res['P']]
    if res['case']:
        rs['case'] = res['case']
    if res['because']:
        rs['because'] = res['because']
    if res.get('text_day'):
        rs['target_text_in_force_from'] = res['text_day']
    if res['held']:
        rs['held'] = _window(*res['held'])
    if res['last']:
        rs['target_last_rendition'] = res['last']
    if res.get('marker'):
        rs['target_marker_rendition'] = res['marker']
    if res['ended_on']:
        rs['target_ended_on'] = res['ended_on']
    if res['broken_by']:
        rs['broken_by'] = {'acts': res['broken_by'], 'basis': res['broken_by_basis']}
    if res['resolution'] == 'resolved':
        tc = target_citation(ref, snap_label)
        if tc:
            rs['target_citation'] = tc
    if cav:
        rs['caveats'] = cav
    rs['basis'] = 'mechanical'
    out['resolution'] = rs
    return out


def target_citation(ref, label):
    rid, kind, num = ref['target_rid'], ref['target_kind'], ref['target_num']
    if kind == 'artikel':
        ans = recheck.bron.get(f'/regulations/{rid}/articles', {'as_of': recheck.SNAPSHOT, 'as_known_on': recheck.AS_KNOWN_ON, 'number': num, 'detail': 'concise'})
        units = ((ans.get('body') or {}).get('data') or {}).get('articles') or []
    elif kind == 'bijlage':
        ans = recheck.bron.get(f'/regulations/{rid}/parts', {'as_of': recheck.SNAPSHOT, 'as_known_on': recheck.AS_KNOWN_ON, 'kind': 'bijlage', 'number': num})
        units = ((ans.get('body') or {}).get('data') or {}).get('parts') or []
    else:
        return None
    if ans['status'] != 200 or not units or not units[0].get('span'):
        return None
    exp = ans['body']['data']['expression']
    return {'register': REGISTER, 'jurisdiction': JURISDICTION, 'regulation': rid, 'rendition': exp['label'],
            'unit': {'kind': kind, 'number': num}, 'fingerprint': 'sha256:' + exp['blob'], 'span': dict(units[0]['span']),
            'in_force': _window(exp['in_force']['from'], exp['in_force'].get('until')),
            'as_of': recheck.SNAPSHOT, 'as_known_on': recheck.AS_KNOWN_ON, 'basis': 'mechanical'}
