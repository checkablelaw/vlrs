"""The 11 reference faults of welsh-law-lean, each read against legislation.gov.uk's point-in-time versions.

    python3 -I -B runs/uk/src/run.py      # LEGISLATION_OFFLINE=1 replays from the cache only

Reads <work>/sources/welsh-law-lean/data/verdicts.json. Writes input.csv, pilot.csv and results/ beside src/.
D is welsh-law-lean's own date, 2026-12-09; K is the day the register was read, 2026-12-11.

A unit is printed in a version when the publisher serves it at that date with words other than its number and heading.
An omitted unit is served as its heading and a row of dots, or not at all (404).
S is the first version date from which the source unit has, without a break, the words it has on D.
"""
import csv
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import legislation as L  # noqa: E402

D, K = '2026-12-09', '2026-12-11'
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
SRC = os.path.join(L.WORK, 'sources', 'welsh-law-lean')
DATE = re.compile(r'^\d{4}-\d{2}-\d{2}$')


def fetch(inst, unit, day=None):
    return L.get(f'/{inst}/{unit}' + (f'/{day}' if day else '') + '/data.xml')


def body(text):
    m = re.search(r'<(Primary|Secondary)\b.*?</\1>', text, re.S)
    b = m.group(0) if m else ''
    b = re.sub(r'<(Title|Number|Pnumber)>.*?</\1>|<CommentaryRef[^>]*/>', '', b, flags=re.S)
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', b)).strip()


def prospective(r):
    """The register marks the requested unit itself, not a part inside it, as not yet in force."""
    uri = re.sub(r'(/\d{4}-\d{2}-\d{2}|/enacted)?/data\.xml$', '', r['url']).replace('https://www.', 'http://www.')
    uri = uri.replace('legislation.gov.uk/', 'legislation.gov.uk/id/', 1)
    m = re.search(r'<[^>]*\bIdURI="' + re.escape(uri) + r'"[^>]*>', r['text'])
    if not m:
        return False
    before = r['text'][:m.start()]
    g = before.rfind('<P1group')
    group = before[g:before.find('>', g) + 1] if g >= 0 and '</P1group>' not in before[g:] else ''
    return 'Status="Prospective"' in m.group(0) + group


def printed(r, as_enacted=False):
    return (r['status'] == 200 and len(re.findall(r'[A-Za-z]{2,}', body(r['text']))) > 0
            and (as_enacted or not prospective(r)))


def versions(text):
    return sorted({v for v in re.findall(r'hasVersion" href="[^"]*/([^/"]+)" title', text) if DATE.match(v)})


def label(unit):
    """section/2/2 -> 2(2); schedule/1/paragraph/4/b -> 4(b): how the register's notes write a unit's number."""
    parts = unit.split('/')
    nums = parts[parts.index('paragraph') + 1:] if 'paragraph' in parts else parts[1:]
    return nums[0] + ''.join(f'({n})' for n in nums[1:])


def notes(text, unit):
    """The register's own annotations (Commentaries) that say a unit was omitted, repealed or substituted.
    Notes that name the unit's own number come first, as a commentary block also holds its ancestors' notes."""
    m = re.search(r'<Commentaries>.*?</Commentaries>', text, re.S)
    if not m:
        return []
    out = []
    for c in re.findall(r'<Commentary\b.*?</Commentary>', m.group(0), re.S):
        w = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', c)).strip()
        if re.search(r'\b(omitted|repealed|substituted)\b', w, re.I):
            out.append(w)
    own = re.compile(r'\b' + re.escape(label(unit)) + r'(?![\d(A-Za-z])')
    return sorted(out, key=lambda w: not own.search(w))


def history(inst, unit):
    """Version dates up to D, from the unit's own document or, when it is not served, its nearest served ancestor."""
    parts, calls = unit.split('/'), []
    while parts:
        r = fetch(inst, '/'.join(parts), D)
        calls.append(r['url'])
        if r['status'] == 200:
            return [v for v in versions(r['text']) if v <= D], '/'.join(parts), calls
        parts = parts[:-1]
    return [], '', calls


def decide(row):
    inst, src, tgt = row['instrument'], row['source_unit'], row['target_unit']
    calls = []
    on_d = fetch(inst, src, D)
    calls.append(on_d['url'])
    out = {'source_fingerprint': on_d.get('sha256', ''), 'source_printed_on_d': printed(on_d)}
    if not printed(on_d):
        return {**out, 'result': 'undetermined', 'case': 'source_not_printed_on_d', 'explanation': 'The publisher serves no text of the source unit on D.'}, calls
    words_d = body(on_d['text'])
    s_days, _, c = history(inst, src)
    calls += c
    S = None
    for v in sorted(s_days, reverse=True):
        r = fetch(inst, src, v)
        calls.append(r['url'])
        if not printed(r) or body(r['text']) != words_d:
            break
        S = v
    if S is None:
        return {**out, 'result': 'undetermined', 'case': 'source_date_unknown', 'explanation': 'No dated version of the source unit has its words on D.'}, calls
    out['source_in_force_from'] = S
    t_days, from_unit, c = history(inst, tgt)
    calls += c
    days = sorted(set(t_days) | {S, D})
    seen = []
    for v in days:
        r = fetch(inst, tgt, v)
        calls.append(r['url'])
        seen.append((v, printed(r), r))
    out['target_versions_from'] = from_unit
    out['target_printed_in'] = ' '.join(v for v, p, _ in seen if p)
    out['target_prospective_in'] = ' '.join(v for v, _, r in seen if r['status'] == 200 and prospective(r))
    at_s = next(p for v, p, _ in seen if v == S)
    if any(p for v, p, _ in seen if v == D):
        return {**out, 'result': 'resolved', 'case': 'printed_on_d', 'explanation': 'The publisher prints the target on D.'}, calls
    if not any(p for _, p, _ in seen):
        enacted = fetch(inst, tgt, 'enacted')
        calls.append(enacted['url'])
        on_d_t = seen[-1][2]
        out['broken_by_note'] = ' | '.join(notes(on_d_t['text'], tgt)[:3])
        if printed(enacted, as_enacted=True):
            return {**out, 'result': 'dangling', 'case': 'printed_only_as_enacted',
                    'explanation': f'{tgt} is printed in the text as enacted, but in no version in force from {days[0]} to D.'}, calls
        return {**out, 'result': 'dangling', 'case': '', 'explanation': f'No version of {inst} from {days[0]} to D, and not the text as enacted, prints {tgt}.'}, calls
    if at_s:
        after = [(v, r) for v, p, r in seen if v > S and not p]
        end, r_end = after[0]
        case = 'ended_after_source'
    else:
        before = [v for v, p, _ in seen if v < S and p]
        if not before:
            return {**out, 'result': 'dangling', 'case': 'printed_only_after_source',
                    'explanation': f'{tgt} is printed only in versions after S ({out["target_printed_in"]}).'}, calls
        end, r_end = next((v, r) for v, p, r in seen if v > before[-1] and not p)
        case = 'ended_on_source_date' if end == S else 'ended_before_source'
    out['target_ended_on'] = end
    found = notes(r_end['text'], tgt)
    if not found and from_unit != tgt:
        r = fetch(inst, from_unit, end)
        calls.append(r['url'])
        found = notes(r['text'], tgt)
    out['broken_by_note'] = ' | '.join(found[:3])
    return {**out, 'result': 'resolved_at_other_date', 'case': case,
            'explanation': f'{tgt} is printed on S ({S}) and not from {end}.' if case == 'ended_after_source'
            else f'{tgt} was last printed before {end}; S is {S}.'}, calls


def main():
    faults = json.load(open(os.path.join(SRC, 'data', 'verdicts.json'), encoding='utf-8'))['reference_faults']
    rows = [{'id': f'uk-wll-{i + 1:02d}', 'instrument': f['from_inst'], 'source_unit': f['src'], 'target_unit': f['target'],
             'kind': f['kind'], 'their_reason': f['why']} for i, f in enumerate(faults)]
    with open(os.path.join(HERE, 'input.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    out = []
    for row in rows:
        res, calls = decide(row)
        out.append({**row, 'D': D, 'K': K, **res, 'basis': 'mechanical',
                    'caveats': 'windows_as_stated_now; publisher_hash_absent; version_bytes_change',
                    'official_url': f'{L.BASE}/{row["instrument"]}/{row["source_unit"]}/{D}', 'calls': calls})
    os.makedirs(os.path.join(HERE, 'results'), exist_ok=True)
    cols = ['id', 'instrument', 'source_unit', 'target_unit', 'kind', 'their_reason', 'D', 'K', 'result', 'case',
            'source_in_force_from', 'target_ended_on', 'target_printed_in', 'target_versions_from', 'target_prospective_in', 'broken_by_note',
            'source_fingerprint', 'source_printed_on_d', 'basis', 'caveats', 'official_url', 'explanation']
    with open(os.path.join(HERE, 'pilot.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(out)
    with open(os.path.join(HERE, 'results', 'rows.jsonl'), 'w', encoding='utf-8') as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n')
    count, by_result = {}, {}
    for x in out:
        k = x['result'] + (f" / {x['case']}" if x['case'] else '')
        count[k] = count.get(k, 0) + 1
        by_result[x['result']] = by_result.get(x['result'], 0) + 1
    with open(os.path.join(HERE, 'results', 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump({'rows': len(out), 'D': D, 'K': K, 'annex': None, 'results': dict(sorted(by_result.items())),
                   'results_by_case': dict(sorted(count.items())), 'review': 'Not reviewed. A trial run under no annex.'}, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(json.dumps(count), L.stats)


if __name__ == '__main__':
    main()
