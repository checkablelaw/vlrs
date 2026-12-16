"""Date lean-eu-law's reference rows by Cellar's metadata, with this run's reader as it stands.

    RECHECK_WORK=$PWD/work python3 -I -B runs/eu/src/date_rows.py pilot|all

Reads results/faults.jsonl and EuLaw/Time/*.lean of lean-eu-law at HIS_COMMIT, checked out as sources/lean-eu-law/ in
the work folder. Writes lean-eu-law/rows-<mode>.jsonl in the work folder.
For each row: S and the target's end from Cellar (register_pilot.meta), the result by register_pilot.decide, and his own
dates beside them. The source's text is not read, so the act as adopted is not checked (adopted=None). The row is settled
twice, without and with the readings of readings.json, and keeps the reading only where it changes the result; the
repealing act's English text is read to check that a reading's or a clause's words stand in it. REGISTER_OFFLINE=1 replays.
"""
import datetime
import glob
import json
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import register as R  # noqa: E402
from register_pilot import D, READINGS, decide, meta, source_day, text, title_day  # noqa: E402

HIS = os.path.join(R.WORK, 'sources', 'lean-eu-law')
HIS_COMMIT = 'b6e8ae52e89fa0f2d51a2c779df9f63ddd77fa6f'
SEED = 20261211
OUT = os.path.join(R.WORK, 'lean-eu-law')
LIFE = re.compile(r'⟨"([^"]+)", (none|some ⟨(\d+), (\d+), (\d+)⟩), (none|some ⟨(\d+), (\d+), (\d+)⟩), (none|some "([^"]*)")⟩')
READ_ENDS = {t: (x['act'], [(p['article'], p['words']) for p in x['parts']], x['end']) for t, x in READINGS['ends'].items()}
READ_NOTES = {t: (x['act'], [(p['article'], p['words']) for p in x['parts']], x['note'], x.get('register_end_stands', False))
              for t, x in READINGS['notes'].items()}
READ_CLAUSES = {t: (x['act'], [(p['article'], p['words']) for p in x['parts']], x['end'] if 'end' in x else x['days'])
                for t, x in READINGS['clauses'].items()}
UNSETTLED = ', and no reading of the repealing act settles which holds: '


def _read(table, target, found=False):
    if target not in table:
        return None
    act, parts, x = table[target][:3]
    r, tt = text(act)
    if not all(w in tt for _, w in parts):
        return None
    said = '; '.join(f"{a} reads '{w}'" for a, w in parts)
    where = (f"(https://eur-lex.europa.eu/legal-content/EN/TXT/?uri=CELEX:{act}, {'found' if found else 'read'} in the "
             f"register's English text {r['final_url']})")
    return x, r, (f'In {act}, {said} {where}: a repeal clause a program found and no model read.' if found else
                  f'Reading: in {act}, {said} {where}.')


def read_end(target, s, clause=False):
    """The target's end as the repealing act's own words give it, where one date holds for the whole act. Basis reading,
    or with clause, the day a repeal clause names that a program found, basis mechanical."""
    got = _read(READ_CLAUSES if clause else READ_ENDS, target, clause)
    if not got or isinstance(got[0], list):
        return None
    ended, r, why = got
    if ended > D:
        return 'resolved', 'act_level', '', why, r['url']
    cs = 'ended_after_source' if ended > s else 'ended_on_source_date' if ended == s else 'ended_before_source'
    return 'resolved_at_other_date', cs, ended, why, r['url']


def read_note(target):
    """A reading of the repealing act that gives no one end for the whole act, in read_end's shape with no result, and
    whether the register's end stands."""
    got = _read(READ_NOTES, target)
    if not got:
        return None
    note, r, why = got
    return None, None, None, f'{why} {note[0].upper()}{note[1:]}.', r['url'], READ_NOTES[target][3]


def own_date(celex, ended, t):
    """A sentence for a row whose end falls before the year in the cited act's CELEX number: Cellar's document date
    of the act, which decide() has already held the end against."""
    year, doc = celex[1:5], t['document'][:1]
    if not ended or not doc or ended[:4] >= year:
        return ''
    return (f" The cited act's number gives the year {year}, but Cellar dates the act itself {doc[0]}, so an end in "
            f"{ended[:4]} is not before it.")


def clause_sentence(target, ended):
    """register_pilot's clause_note for a clause that leaves the register's end standing: only where the row has an end
    and the clause's words are in the repealing act's text."""
    got = _read(READ_CLAUSES, target, True) if ended else None
    if not got or not isinstance(got[0], list):
        return ''
    days = got[0]
    named = ' and '.join([', '.join(days[:-1]), days[-1]] if len(days) > 1 else days)
    if ended in days:
        return f' The repeal clause names {named}; the end here is the register\'s, {ended}, and no model read which day ends the whole act.'
    return f' The repeal clause names {named}, not {ended}. A later act may have moved the repeal; none was read, so the register\'s end stands.'


def apply_note(res, case, ended, why, note):
    """A note quotes the reading where the register states several ends. Where the row has one end, the reading disowns
    it and the row is undetermined, unless the note says the register's end stands."""
    if not ended or note[5]:
        return res, case, ended, 'mechanical', f'{why.replace(UNSETTLED, ": ")} {note[3]}'
    stated, s = why.partition(', so the act ended')[0], re.search(r'\bS is (\d{4}-\d\d-\d\d)', why)
    return ('undetermined', 'end_disowned_by_reading', '', 'reading',
            f'{stated}, which would end the act on {ended}. {note[3]} This reading takes the register\'s end away, so the row '
            f'gives no end.' + (f' S is {s[1]}.' if s else ''))


def explain(why, t, got, overrides, by='reading'):
    """One account per row: what the register states, the reading, and either that the reading overrides the register
    and the day the field holds, or what the reading leaves open. The end is printed once."""
    s = re.search(r'\bS is (\d{4}-\d\d-\d\d)', why)
    if not overrides:
        return f'{why.replace(UNSETTLED, ": ")} {got[3]}'
    eov = t['end_of_validity']
    stated = (f'The register states an end of validity of {eov[0]}.' if len(eov) == 1 else
              f'The register states {len(eov)} ends of validity ({", ".join(eov)}).')
    over = f'the act ended {got[2]}' if got[2] else 'the act is in force on D'
    return f'{stated} {got[3]} This {by} overrides the register: {over}.' + (f' S is {s[1]}.' if s else '')


def days(a, b):
    return (datetime.date.fromisoformat(a) - datetime.date.fromisoformat(b)).days


def repealer_entry(rc, repealers):
    """The days the register lists as the repealing act's entry into force. In a replay, an act whose metadata the cache
    lacks lists none: the published rows were made so, and lean-eu-law's README counts those acts as not fetched."""
    if rc not in repealers:
        try:
            repealers[rc] = meta(rc)['entry_into_force']
        except RuntimeError:
            repealers[rc] = []
    return repealers[rc]


def settle(o, t, s, found, repealers, readings):
    """The row as the register and the program-found clauses give it, or with readings, as a model's reading of the
    repealing act gives it. main() keeps the first unless the reading changes the result."""
    res, case, ended, why = found
    basis, read, unread = 'mechanical', [], []
    if case in ('source_date_unknown', 'source_before_target', 'target_regulation_unknown', 'end_before_target'):
        return res, case, ended, why, basis, read, unread
    got = read_end(o['dst_celex'], source_day(s)) if readings else None
    note = read_note(o['dst_celex']) if readings else None
    clause = None if got or (readings and o['dst_celex'] in READ_NOTES) else read_end(o['dst_celex'], source_day(s), clause=True)
    if got and (got[0], got[1], got[2]) != (res, case, ended):
        res, case, ended, why, read = got[0], got[1], got[2], explain(why, t, got, True), [got[4]]
        basis = 'reading'
    elif got:
        why, read = f'{why} {got[3]} The reading agrees with the register.', [got[4]]
    elif note:
        res, case, ended, basis, why = apply_note(res, case, ended, why, note)
        read = [note[4]]
    elif clause:
        res, case, ended, why = clause[0], clause[1], clause[2], explain(why, t, clause, True, 'clause')
        read = [clause[4]]
    else:
        eov = [e for e in t['end_of_validity'] if not e.startswith('9999')]
        at = [rc for rc in t['repealed_by'] if set(eov) & set(repealer_entry(rc, repealers))]
        if at:
            unread.append('end_equals_repealer_entry_into_force')
            why += (f" The register's end of validity is the day {', '.join(at)} entered into force, and nobody has read "
                    f"its repealing article, so the end is the register's, unread.")
        if eov and o['repealed_date'] and all(abs(days(o['repealed_date'], e)) > 1 for e in eov):
            unread.append('lean_eu_law_date_differs')
            why += (f" lean-eu-law gives {o['repealed_date']} as the repeal date, more than a day from the register's end, "
                    f"and nobody has read the repealing article.")
        why += clause_sentence(o['dst_celex'], ended)
    why += own_date(o['dst_celex'], ended, t)
    return res, case, ended, why, basis, read, unread


def day(y, m, d):
    return f'{int(y):04d}-{int(m):02d}-{int(d):02d}' if y else ''


def lifespans():
    out = {}
    for p in sorted(glob.glob(os.path.join(HIS, 'EuLaw', 'Time', '*.lean'))):
        for m in LIFE.finditer(open(p, encoding='utf-8').read()):
            out[m.group(1)] = (day(*m.group(3, 4, 5)), day(*m.group(7, 8, 9)), m.group(11) or '')
    return out


def main():
    mode = sys.argv[1]
    head = subprocess.run(['git', '-C', HIS, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if head != HIS_COMMIT:
        sys.exit(f'lean-eu-law is at {head}, not {HIS_COMMIT}')
    rows = [json.loads(l) for l in open(os.path.join(HIS, 'results', 'faults.jsonl'), encoding='utf-8')]
    idx = sorted(random.Random(SEED).sample(range(len(rows)), 60)) if mode == 'pilot' else range(len(rows))
    life = lifespans()
    metas, repealers, out = {}, {}, []
    for n, i in enumerate(idx):
        o = rows[i]
        t = metas.setdefault(o['dst_celex'], {**meta(o['dst_celex']), 'title': title_day(o['dst_title'])})
        s = metas.setdefault(o['src_celex'], {**meta(o['src_celex']), 'title': title_day(o['src_title'])})
        found = decide(o, t, s, None)
        res, case, ended, why, basis, read, unread = settle(o, t, s, found, repealers, False)
        if 'Reading:' in why:
            raise SystemExit(f'{o["id"]}: the run without readings quotes one')
        got = settle(o, t, s, found, repealers, True)
        if got[:3] != (res, case, ended):
            res, case, ended, why, basis, read, unread = got[:4] + ('reading',) + got[5:]
        model_read = o['dst_celex'] in READ_ENDS or o['dst_celex'] in READ_NOTES
        if model_read and basis == 'mechanical':
            why = why.replace('nobody has read', 'no person has read').replace(
                ', and no reading of the repealing act settles which holds: ', ', and the register does not say which holds: ')
        sl, tl = life.get(o['src_act'], ('', '', '')), life.get(o['dst_act'], ('', '', ''))
        out.append({'his_id': o['id'], 'his_line': i + 1, 'context': o['context'], 'scope': o['scope'],
                    'src_act': o['src_act'], 'src_celex': o['src_celex'], 'src_title': o['src_title'], 'src_par': o['src_par'],
                    'dst_act': o['dst_act'], 'dst_celex': o['dst_celex'], 'dst_title': o['dst_title'], 'dst_par': o['dst_par'],
                    'words': o['words'], 'lean_module': o['lean_module'],
                    'his_repealed_date': o['repealed_date'], 'his_repealed_by': o['repealed_by'],
                    'his_src_valid_from': sl[0], 'his_dst_valid_until': tl[1], 'his_dst_repealed_by': tl[2],
                    'cellar_src_entry_into_force': s['entry_into_force'], 'cellar_src_known': s['known'],
                    'cellar_dst_known': t['known'], 'cellar_dst_in_force': t['in_force'],
                    'cellar_dst_end_of_validity': t['end_of_validity'], 'cellar_dst_entry_into_force': t['entry_into_force'],
                    'cellar_dst_repealed_by': t['repealed_by'],
                    'S': source_day(s) or '', 'result': res, 'case': case, 'target_ended_on': ended, 'explanation': why,
                    'basis': basis, 'model_read': model_read, 'end_unread': unread, 'calls': t['calls'] + s['calls'] + read})
        if n % 500 == 0:
            print(n, o['id'], R.stats, flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'rows-{mode}.jsonl'), 'w', encoding='utf-8') as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n')
    print(len(out), 'rows; register', R.stats, 'D', D)


if __name__ == '__main__':
    main()
