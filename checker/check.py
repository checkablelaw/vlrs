import collections, copy, datetime, glob, hashlib, html, json, os, re, sys, time, urllib.request
from jsonschema import Draft202012Validator, ValidationError, validators
from referencing import Registry, Resource

ROOT = sys.argv[1]
CACHE = sys.argv[2]
AGENT = os.environ.get('VLRS_USER_AGENT', 'vlrs-checker (+https://checkablelaw.org/standards/vlrs)')
PAUSE = 0.6
if os.path.isdir(CACHE) and not os.path.isfile(f'{CACHE}/formalisation.json') and any(not n.startswith(('blob-', 'pub-', '.')) for n in os.listdir(CACHE)):
    print(f"{CACHE}: neither a standard's folder nor a run's folder: a run's folder holds formalisation.json, and a cache holds only the checker's own blob- and pub- files", file=sys.stderr)
    sys.exit(2)
os.makedirs(CACHE, exist_ok=True)


def fetch(url, path):
    time.sleep(PAUSE)
    with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': AGENT}), timeout=120) as r:
        body = r.read()
    with open(path, 'wb') as f:
        f.write(body)
    print(f'got  {url}')


def whole_value(validator, pattern, instance, schema):
    # JSON Schema reads a pattern as ECMA-262, where $ matches only at the end; Python's $ also matches before a final line feed.
    if validator.is_type(instance, 'string') and not re.search(re.sub(r'(?<!\\)\$', r'\\Z', pattern), instance):
        yield ValidationError(f'{instance!r} does not match {pattern!r}')


# Registered for the dialect, or a $ref into another schema that names $schema falls back to the stock validator.
Validator = validators.validates(Draft202012Validator.META_SCHEMA['$id'])(validators.extend(Draft202012Validator, {'pattern': whole_value}))


def load(folder):
    schemas = {}
    for f in glob.glob(f'{folder}/schema/*.schema.json'):
        s = json.load(open(f))
        Draft202012Validator.check_schema(s)
        schemas[os.path.basename(f)] = s
    reg = Registry().with_resources([(s['$id'], Resource.from_contents(s)) for s in schemas.values()])
    return {k: Validator(s, registry=reg) for k, s in schemas.items()}


V = load(ROOT)
fails = 0


def errs(name, doc):
    return [f'{"/".join(map(str, e.absolute_path))}: {e.message[:120]}' for e in V[name].iter_errors(doc)]


VERSION = re.search(r'^VLRS (\d+\.\d+\.\d+(?:-[0-9A-Za-z.]+?)?),', open(f'{ROOT}/core.md').read().split('\n', 3)[2]).group(1)
RELEASED = sorted(os.listdir(f'{ROOT}/releases')) if os.path.isdir(f'{ROOT}/releases') else []
WITHOUT_RULES = {'0.1.0-beta.1'}
CHECKED = VERSION


def other_version(standard):
    return [] if standard == CHECKED else [f'names {standard}, not {CHECKED}']


S_CASES = {'ended_after_source': 'after', 'ended_on_source_date': 'equal to', 'ended_before_source': 'before'}
DATE_COLUMNS = ('as_of', 'as_known_on', 'source_in_force_from', 'words_in_source_from', 'source_coverage_from', 'source_regulation_dated', 'target_regulation_dated',
                'target_ended_on', 'target_text_in_force_from', 'held_from', 'held_until', 'coverage_from')
FIRST_DAY = '1200-01-01'


def eli_work(url):
    m = re.search(r'/eli/([^#?]*)', url) if isinstance(url, str) else None
    if not m:
        return None
    out = []
    for s in m.group(1).split('/'):
        if s == '' or (len(out) >= 3 and re.fullmatch(r'\d{8}|[a-z]{2}', s)):
            break
        out.append(s)
    return '/'.join(out)


def flat(ref):
    """A reference's values in the columns of a fault row, as 10.5 reads them."""
    r = ref.get('resolution') if isinstance(ref.get('resolution'), dict) else {}
    s = ref.get('source') if isinstance(ref.get('source'), dict) else {}
    out = {k: r[k] for k in ('as_of', 'as_known_on', 'source_in_force_from', 'words_in_source_from', 'source_coverage_from', 'source_regulation_dated',
                             'target_regulation_dated', 'target_ended_on', 'target_text_in_force_from', 'reads', 'basis') if k in r}
    for k, c in (('result', 'resolution'), ('case', 'resolution_case'), ('case_at_words', 'resolution_case_at_words')):
        if k in r: out[c] = r[k]
    if isinstance(r.get('held'), dict):
        out['held_from'] = r['held'].get('from'); out['held_until'] = r['held'].get('until')
    if isinstance(r.get('coverage'), dict) and 'from' in r['coverage']:
        out['coverage_from'] = r['coverage']['from']
    out['caveats'] = [c for x in (r, s) if isinstance(x.get('caveats'), list) for c in x['caveats']]
    out['source_rendition'] = s.get('rendition'); out['official_url'] = s.get('publisher_url')
    out.update({k: ref[k] for k in ('asserted', 'read_by') if k in ref})
    if isinstance(ref.get('target'), dict):
        out['target_regulation'] = ref['target'].get('regulation')
        u = ref['target'].get('unit')
        out['target_unit'] = f'{u.get("kind")} {u.get("number", u.get("position"))}' if isinstance(u, dict) else None
    return out


def rules(r):
    """The rules of core 10.5 one row breaks, as (rule, problem); rules 6 and 9 are id_rules and end_rules."""
    day = lambda k: r.get(k) if isinstance(r.get(k), str) else None
    S, W, E, D, hf, hu = day('source_in_force_from'), day('words_in_source_from'), day('target_ended_on'), day('as_of'), day('held_from'), day('held_until')
    case, wcase = r.get('resolution_case'), r.get('resolution_case_at_words')
    kinds = {c.get('kind') for c in r.get('caveats') or [] if isinstance(c, dict)} if isinstance(r.get('caveats'), list) else set()
    out = []
    a, b = eli_work(r.get('official_url')), eli_work(r.get('source_rendition'))
    if a and b and a != b:
        out.append((1, f'source_rendition names the work {b}, official_url names {a}'))
    for c, start, name in ((case, S, 'source_in_force_from'), (wcase, W, 'words_in_source_from')):
        if c in S_CASES and start and E and not {'after': E > start, 'equal to': E == start, 'before': E < start}[S_CASES[c]]:
            out.append((2, f'{c} needs target_ended_on {E} {S_CASES[c]} {name} {start}'))
    if r.get('resolution') == 'resolved_at_other_date' and E and D and E > D:
        out.append((2, f'target_ended_on {E} is after as_of {D}'))
    for c in dict.fromkeys(x for x in (case, wcase) if x in S_CASES):
        if not E:
            out.append((2, f'{c} states no target_ended_on'))
    if case == 'ended_after_source':
        if (S and hf and hf != S) or (hu and (hu < (S or hu) or (E and hu >= E))):
            out.append((3, f'the held window {hf} to {hu} is not from source_in_force_from {S} to before target_ended_on {E}'))
    elif ('held_from' in r or 'held_until' in r) and (case in ('ended_on_source_date', 'ended_before_source', 'ended_before_coverage') or r.get('resolution') == 'dangling'):
        out.append((3, f'{case or "dangling"} states a held window'))
    if S and D and S > D and 'not_commenced' not in kinds:
        out.append((4, f'source_in_force_from {S} is after as_of {D} without not_commenced'))
    issued_on = [c.get('issued_on') for c in r.get('caveats') or [] if isinstance(c, dict) and c.get('kind') == 'retroactive_commencement' and c.get('in_force_from') == S] if isinstance(r.get('caveats'), list) else []
    issued_on = [d for d in issued_on if isinstance(d, str) and S and d > S]
    if W and issued_on and W < max(issued_on):
        out.append((4, f'words_in_source_from {W} is before issued_on {max(issued_on)} of retroactive_commencement'))
    elif W and S and W > S and not issued_on:
        out.append((4, f'words_in_source_from {W} is after source_in_force_from {S}'))
    if W and D and W > D:
        out.append((4, f'words_in_source_from {W} is after as_of {D}'))
    if S and S == day('source_coverage_from') and 'source_date_from_rendition' in kinds:
        out.append((5, f'source_in_force_from {S} is source_coverage_from, with source_date_from_rendition'))
    if case == 'ended_before_coverage' and E and E == day('coverage_from') and 'ended_on_coverage_start' not in kinds:
        out.append((5, f'target_ended_on {E} is coverage_from, without ended_on_coverage_start'))
    if (r.get('basis') == 'reading' or r.get('asserted') == 'reader') and not isinstance(r.get('read_by'), dict):
        out.append((11, f"basis {r.get('basis')}, asserted {r.get('asserted')}, without read_by"))
    for k in DATE_COLUMNS:
        if day(k) and day(k) < FIRST_DAY:
            out.append((7, f'{k} {day(k)} is before {FIRST_DAY}'))
    issued, cited = day('source_regulation_dated'), day('target_regulation_dated')
    if S and issued and S < issued:
        named = [c for c in r.get('caveats') or [] if isinstance(c, dict) and c.get('kind') == 'retroactive_commencement'] if isinstance(r.get('caveats'), list) else []
        if not any(c.get('in_force_from') == S and c.get('issued_on') == issued for c in named):
            out.append((8, f'source_in_force_from {S} is before source_regulation_dated {issued} without retroactive_commencement naming both'))
        if not W:
            out.append((8, f'source_in_force_from {S} is before source_regulation_dated {issued} and the row states no words_in_source_from'))
    if W and issued and W < issued:
        out.append((8, f'words_in_source_from {W} is before source_regulation_dated {issued}, the day the citing act was issued'))
    for start, name, c in ((S, 'source_in_force_from', case), (W, 'words_in_source_from', wcase)):
        if cited and start and start < cited and c in S_CASES:
            out.append((8, f'{c} on {name} {start}, before target_regulation_dated {cited}, the day the cited act was issued'))
    known = day('as_known_on')
    read_on = [c.get('manifest_read_on') for c in r.get('caveats') or [] if isinstance(c, dict) and c.get('kind') == 'windows_as_stated_now'] if isinstance(r.get('caveats'), list) else []
    read_on = [d for d in read_on if isinstance(d, str)]
    for d in read_on:
        if known and d < known:
            out.append((10, f'windows_as_stated_now gives manifest_read_on {d}, before as_known_on {known}'))
    for x in r['reads'] if isinstance(r.get('reads'), list) else []:
        d = x.get('read') if isinstance(x, dict) else None
        if isinstance(d, str) and known and d > known and not any(d <= m for m in read_on):
            out.append((10, f'a page read on {d}, after as_known_on {known}, without windows_as_stated_now from that day'))
    return out


def id_rules(ids):
    seen = collections.Counter(i for i in ids if isinstance(i, str))
    return [(6, f'id {i} occurs {n} times') for i, n in seen.items() if n > 1]


def end_rules(rows):
    """Rule 9 of core 10.5, over the result rows of a folder or a vector, in fault-row columns."""
    out, ends = [], {}
    for r in rows:
        E = r.get('target_ended_on')
        target = r.get('target_unit') or r.get('target_citation')
        if r.get('resolution') == 'resolved_at_other_date' and isinstance(E, str) and isinstance(r.get('target_regulation'), str) and isinstance(target, str):
            whole_act = 'target_unit' not in r and 'coverage_from' not in r
            ends.setdefault((r['target_regulation'], target, r.get('as_of'), r.get('as_known_on'), None if whole_act else r.get('source_in_force_from')), {}).setdefault(E, r.get('id'))
    for (reg, unit, _, _, S), days in ends.items():
        if len(days) > 1:
            out.append((9, f'{reg} {unit}'.rstrip() + (f' at S {S}' if S else '') + ' ends on ' + ', '.join(f'{d} ({i})' for d, i in sorted(days.items()))))
    return out


def before(a, b):
    return a < b


def holds(windows, d):
    return any(w['from'] <= d <= w.get('until', '9999-12-31') for w in windows)


NOT_FROM_DATES = {'target_regulation_unknown', 'target_not_in_register', 'target_regulation_unread', 'unit_ambiguous', 'source_outside_units', 'source_date_unknown', 'renditions_unread'}


def replay(r):
    D, C, P, S, because = r['as_of'], r.get('coverage', {}).get('from'), r.get('printed', []), r.get('source_in_force_from'), r.get('because')
    if holds(P, D):
        return 'resolved', None
    if because in NOT_FROM_DATES and (because not in ('source_outside_units', 'source_date_unknown') or P):
        return 'undetermined', because
    if P and S and S < C:
        return 'undetermined', 'source_before_coverage'
    if P and D < C:
        return 'undetermined', 'date_before_coverage'
    if not P:
        return ('resolved_at_other_date', 'ended_before_coverage') if 'target_marker_rendition' in r else ('dangling', None)
    if S is None:
        return 'invalid', 'source_in_force_from_missing'
    if holds(P, S):
        return 'resolved_at_other_date', 'ended_after_source'
    if all(w.get('until', '9999-12-31') < S for w in P):
        return 'resolved_at_other_date', 'ended_on_source_date' if ended_on(P) == S else 'ended_before_source'
    return 'resolved_at_other_date', 'printed_after_source'


def ended_on(P):
    return (datetime.date.fromisoformat(max(w['until'] for w in P)) + datetime.timedelta(days=1)).isoformat()


def number_in_words(words, number):
    n = number.lower()
    return any(n in (t.lower(), t.lower().removesuffix('.')) for t in re.findall(r'[0-9A-Za-z.:]+', words))


def sha256(b):
    return 'sha256:' + hashlib.sha256(b).hexdigest()


def document(fingerprint):
    p = f'{CACHE}/blob-{fingerprint.removeprefix("sha256:")}'
    if not os.path.exists(p):
        fetch(DOCUMENTS[fingerprint], p + '.part')
        if sha256(open(p + '.part', 'rb').read()) != fingerprint:
            os.remove(p + '.part')
            sys.exit(f'FAIL the publisher served other bytes than {fingerprint} at {DOCUMENTS[fingerprint]}')
        os.rename(p + '.part', p)
    return open(p, 'rb').read()


def spans(c):
    b = document(c['fingerprint'])
    assert sha256(b) == c['fingerprint']
    assert 'fingerprint' not in c['span'] or sha256(b[c['span']['start']:c['span']['end']]) == c['span']['fingerprint']
    return b


def row(v):
    ref = v['expected']['reference']; r = ref['resolution']; s = ref['source']
    out = {'id': v['name'], 'family': 'reference', 'kind': 'danglingRef' if r['result'] == 'dangling' else 'refToInactive',
           'basis': r['basis'], 'citation': f'{s["regulation"]} {s["unit"]["kind"]} {s["unit"].get("number", s["unit"].get("position"))}',
           'official_url': s['publisher_url'], 'words': '', 'target_citation': f'{ref["target"]["regulation"]} artikel {ref["target"]["unit"]["number"]}',
           'explanation': v['description'], 'lean_decl': '', 'as_of': r['as_of'], 'as_known_on': r['as_known_on'],
           'register': s['register'], 'jurisdiction': s['jurisdiction'], 'source_regulation': s['regulation'], 'source_rendition': s['rendition'],
           'source_unit': out_unit(s['unit']), 'source_fingerprint': s['fingerprint'], 'source_span_start': s['span']['start'], 'source_span_end': s['span']['end'],
           'reference_span_start': ref['reference_span']['start'], 'reference_span_end': ref['reference_span']['end'],
           'target_regulation': ref['target']['regulation'], 'target_unit': out_unit(ref['target']['unit']),
           'coverage_from': r['coverage']['from'], 'resolution': r['result'], 'asserted': ref['asserted'], 'standard': v['standard']}
    for k in ('source_in_force_from', 'target_last_rendition', 'target_ended_on', 'target_marker_rendition'):
        if k in r: out[k] = r[k]
    if 'case' in r: out['resolution_case'] = r['case']
    if 'held' in r: out['held_from'] = r['held']['from']; out['held_until'] = r['held'].get('until', r['as_of'])
    if 'broken_by' in r: out['broken_by'] = r['broken_by']['acts']; out['broken_by_basis'] = r['broken_by']['basis']
    if 'caveats' in r: out['caveats'] = r['caveats']
    return out


def out_unit(u):
    return f'{u["kind"]} {u.get("number", u.get("position"))}'


def report(label, problems):
    global fails
    if problems:
        fails += 1
        print(f'FAIL {label}'); [print('   ', p) for p in problems]
    else:
        print(f'ok   {label}')


RUN_FILES = {'results/faults.jsonl': 'fault-row.schema.json', 'controls/seeded.jsonl': 'fault-row.schema.json', 'results/references.jsonl': 'reference.schema.json'}


class Refused(Exception):
    pass


def unique(pairs):
    if len({k for k, _ in pairs}) < len(pairs):
        raise Refused('duplicate_name')
    return dict(pairs)


def finite(text, kind):
    try:
        value = kind(text)
        if float(value) in (float('inf'), float('-inf')):
            raise Refused('not_finite')
    except OverflowError:
        raise Refused('not_finite')
    return value


def no_lone_surrogate(v):
    items = v.items() if isinstance(v, dict) else enumerate(v) if isinstance(v, list) else ()
    for k, x in items:
        for s in (k, x):
            if isinstance(s, str) and any(0xD800 <= ord(c) <= 0xDFFF for c in s):
                raise Refused('lone_surrogate')
        no_lone_surrogate(x)


def i_json(text):
    """Parses as Seal does: refuses a duplicate name, a lone surrogate, a number past the largest double, NaN and Infinity."""
    def constant(name):
        raise Refused('not_json')
    try:
        v = json.loads(text, object_pairs_hook=unique, parse_float=lambda s: finite(s, float), parse_int=lambda s: finite(s, int), parse_constant=constant)
    except ValueError:
        raise Refused('not_json')
    if isinstance(v, str) and any(0xD800 <= ord(c) <= 0xDFFF for c in v):
        raise Refused('lone_surrogate')
    no_lone_surrogate(v)
    return v


def folder_version(form, folder):
    """The version a folder names (core 9): its conformance's, else the first a row names, passing over one that is neither released nor the draft."""
    if isinstance(form, dict) and isinstance(form.get('conformance'), dict) and form['conformance'].get('standard') in RELEASED + [VERSION]:
        return form['conformance']['standard']
    for name in RUN_FILES:
        try:
            with open(f'{folder}/{name}', encoding='utf-8') as f:
                for raw in f:
                    try:
                        standard = json.loads(raw).get('standard')
                    except (ValueError, AttributeError):
                        continue
                    if standard in RELEASED + [VERSION]:
                        return standard
        except (OSError, UnicodeDecodeError):
            continue
    return VERSION


def check_run(folder):
    """A run's folder, offline: the same lines in the same order as `check law <folder>` in Checkable CLI."""
    try:
        with open(f'{folder}/formalisation.json', 'rb') as f:
            form = i_json(f.read().decode('utf-8'))
    except (OSError, UnicodeDecodeError, Refused) as e:
        sys.exit(f'{folder}/formalisation.json is not JSON: {e}')
    global V, CHECKED
    CHECKED = folder_version(form, folder)
    if CHECKED != VERSION:
        V = load(f'{ROOT}/releases/{CHECKED}')
    print("checking a run's folder")
    rows, checks, ids, results = 0, 0, [], []

    def line(label, problems):
        nonlocal checks
        checks += 1
        report(label, problems)

    line('formalisation.json against formalisation.schema.json', errs('formalisation.schema.json', form))
    if isinstance(form, dict) and isinstance(form.get('conformance'), dict) and 'standard' in form['conformance']:
        line(f'formalisation.json names the version checked, {CHECKED}', other_version(form['conformance']['standard']))
    for name, schema in RUN_FILES.items():
        try:
            with open(f'{folder}/{name}', 'rb') as f:
                text = f.read().decode('utf-8')
        except FileNotFoundError:
            line(name, ['missing'])
            continue
        except UnicodeDecodeError:
            line(name, ['is not UTF-8'])
            continue
        for i, raw in enumerate(text.split('\n')):
            if not raw.strip():
                continue
            rows += 1
            label = f'{name} line {i + 1}'
            try:
                row = i_json(raw)
            except Refused as e:
                line(label, [f'is not JSON: {e}'])
                continue
            if isinstance(row, dict):
                ids.append(row.get('id'))
            if schema == 'reference.schema.json' and isinstance(row, dict):
                row.pop('id', None)
            line(f'{label} against {schema}', errs(schema, row))
            if schema == 'fault-row.schema.json' and isinstance(row, dict) and 'standard' in row:
                line(f'{label} names the version checked, {CHECKED}', other_version(row['standard']))
            if CHECKED not in WITHOUT_RULES and isinstance(row, dict):
                as_row = flat(row) if schema == 'reference.schema.json' else row
                line(f'{label} meets the rules of 10.5', [f'rule {n}: {p}' for n, p in rules(as_row)])
                if name.startswith('results/'):
                    results.append({**as_row, 'id': ids[-1]})
    if CHECKED not in WITHOUT_RULES:
        line('every id once in the three files, rule 6 of 10.5', [f'rule {n}: {p}' for n, p in id_rules(ids)])
        line('one end for each target in the results, rule 9 of 10.5', [f'rule {n}: {p}' for n, p in end_rules(results)])
    for here, dirs, files in sorted(os.walk(folder)):
        dirs.sort()
        for f in sorted(files):
            name = os.path.relpath(os.path.join(here, f), folder)
            if name.endswith('.jsonl') and name not in RUN_FILES:
                line(name, ['holds rows the checker does not read'])
    print(f'{rows} row(s), {checks} check(s), {fails} failure(s)')
    sys.exit(1 if fails else 0)


if os.path.isfile(f'{CACHE}/formalisation.json'):
    fails = 0
    try:
        check_run(CACHE)
    except SystemExit as e:
        if isinstance(e.code, str):
            print(e.code, file=sys.stderr)
            sys.exit(2)
        raise


for name in sorted(V):
    address = f'https://checkablelaw.org/standards/vlrs/schema/{VERSION}/{name}'
    report(f'schema/{name} is identified by {address}', [] if V[name].schema['$id'] == address else [f'its $id is {V[name].schema["$id"]}'])

vectors = sorted(glob.glob(f'{ROOT}/vectors/*/*.json'))
DOCUMENTS = {s['fingerprint']: s['url'] for f in vectors for s in json.load(open(f)).get('sources', []) if s['role'] == 'document'}
skips = 0
rows = []
for f in vectors:
    v = json.load(open(f)); name = os.path.relpath(f, ROOT)
    report(f'{name} against vector.schema.json', errs('vector.schema.json', v))
    report(f'{name} names the version checked, {VERSION}', other_version(v['standard']))
    e = v['expected']
    if 'rows' in e:
        found = sorted({n for r in e['rows'] for n, _ in rules(r)} | {n for n, _ in id_rules([r.get('id') for r in e['rows']]) + end_rules(e['rows'])})
        report(f'{name} breaks ' + (f'rule(s) {", ".join(map(str, e["fails"]))} of 10.5' if e['fails'] else 'no rule of 10.5'), [] if found == sorted(e['fails']) else [f'breaks {found}'])
        continue
    cites = ([e['citation']] if 'citation' in e else []) + e.get('citations', [])
    if 'reference' in e:
        ref = e['reference']; cites.append(ref['source'])
        b = spans(ref['source'])
        rs = ref['reference_span']; tag = b[rs['start']:rs['end']]
        ok = tag.startswith(b'<extref') and ref['target']['regulation'].encode() in tag and ('fingerprint' not in rs or sha256(tag) == rs['fingerprint'])
        got = replay(ref['resolution'])
        want = (ref['resolution']['result'], ref['resolution'].get('case') or ref['resolution'].get('because'))
        report(f'{name} replay 6.5 -> {got[0]} {got[1] or ""}'.rstrip(), [] if got == want and ok else [f'want {want}, tag ok {ok}'])
        if want[1] in ('ended_after_source', 'ended_on_source_date', 'ended_before_source'):
            report(f'{name} target_ended_on is the day after P ends', [] if ref['resolution']['target_ended_on'] == ended_on(ref['resolution']['printed']) else [ended_on(ref['resolution']['printed'])])
        if 'tag_check' in ref:
            words = html.unescape(re.sub(r'<[^>]+>', '', tag.decode()))
            report(f'{name} tag_check recomputed from the tag\'s words {words!r}', [] if number_in_words(words, ref['target']['unit']['number']) is ref['tag_check']['number_in_words'] else ['differs'])
        report(f'{name} meets the rules of 10.5', [f'rule {n}: {p}' for n, p in rules(flat(ref))])
        if 'target_citation' in ref['resolution']: cites.append(ref['resolution']['target_citation'])
        if ref['resolution']['result'] in ('dangling', 'resolved_at_other_date'): rows.append(row(v))
    for c in cites: spans(c)
    for s in v['sources']:
        if s['role'] == 'document':
            if sha256(document(s['fingerprint'])) != s['fingerprint']:
                report(f'{name} source {s["url"]}', ['fingerprint differs'])
            continue
        p = f'{CACHE}/pub-{s["regulation"]}_manifest.xml'
        if not os.path.exists(p):
            fetch(s['url'], p)
        if sha256(open(p, 'rb').read()) != s['fingerprint']:
            skips += 1
            print(f'skip {name} manifest {s["regulation"]}: the publisher now serves another manifest than the one read on {s["retrieved"]}')
    report(f'{name} {len(cites)} citation(s): fingerprint and span re-hashed from the publisher bytes', [])

for r in rows:
    report(f'fault row {r["id"]} against fault-row.schema.json', errs('fault-row.schema.json', r))
    report(f'fault row {r["id"]} names the version checked, {VERSION}', other_version(r['standard']))
    report(f'fault row {r["id"]} meets the rules of 10.5', [f'rule {n}: {p}' for n, p in rules(r)])
form = {'jurisdiction': 'NL', 'scope': ['statutes', 'regulations'], 'as_of': '2026-12-10', 'as_known_on': '2026-12-10',
        'conformance': {'standard': '0.1.0-beta.2', 'level': 3, 'register': 'bwb', 'checked_on': '2026-12-10', 'checked_by': 'example'},
        'sources': [{'url': 'https://repository.officiele-overheidspublicaties.nl/bwb/BWBR0001854/manifest.xml', 'retrieved': '2026-12-10', 'sha256': 'sha256:' + '0' * 64, 'register': 'bwb',
                     'manifest': {'regulation': 'BWBR0001854', 'fingerprint': 'sha256:' + '0' * 64, 'retrieved': '2026-12-10'}}],
        'coverage': [{'regulation': 'BWBR0001854', 'from': '2002-04-01', 'held': 126, 'named': 126}], 'register_starts': '2002-05-01'}
report('example formalisation.json against formalisation.schema.json', errs('formalisation.schema.json', form))
report(f'example formalisation.json names the version checked, {VERSION}', other_version(form['conformance']['standard']))

print('negative controls, each must be refused:')
v0 = json.load(open(f'{ROOT}/vectors/nl/ended-before-source.json'))
controls = []
c = copy.deepcopy(v0); c['expected']['reference']['resolution']['result'] = 'dangling'; controls.append(('dangling with printed days', c))
c = copy.deepcopy(v0); del c['expected']['reference']['resolution']['case']; controls.append(('other date without case', c))
c = copy.deepcopy(v0); c['expected']['reference']['resolution']['caveats'] = [{'kind': 'truncated', 'window': 5}]; controls.append(('inferred act without act_inferred', c))
c = copy.deepcopy(v0); c['expected']['reference']['source']['basis'] = 'proved'; controls.append(('basis proved', c))
d = v0['expected']['reference']['source']['fingerprint']
c = copy.deepcopy(v0); c['expected']['reference']['source']['fingerprint'] = d.removeprefix('sha256:'); controls.append(('bare hex fingerprint', c))
c = copy.deepcopy(v0); c['expected']['reference']['source']['fingerprint'] = 'sha256:' + d.removeprefix('sha256:').upper(); controls.append(('uppercase fingerprint', c))
c = copy.deepcopy(v0); c['expected']['reference']['source']['fingerprint'] = d.upper(); controls.append(('uppercase prefix and fingerprint', c))
c = copy.deepcopy(v0); c['expected']['reference']['source']['digest'] = c['expected']['reference']['source'].pop('fingerprint'); controls.append(('the old member name digest', c))
c = copy.deepcopy(v0); c['expected']['reference']['source']['caveats'].append({'kind': 'made_up'}); controls.append(('caveat outside the closed list', c))
c = copy.deepcopy(v0); del c['expected']['reference']['source']['as_known_on']; controls.append(('as_of without as_known_on', c))
for label, doc in controls:
    e = errs('vector.schema.json', doc)
    report(f'  refused: {label}', [] if e else ['accepted'])
u = json.load(open(f'{ROOT}/vectors/nl/undetermined.json'))
c = copy.deepcopy(u); c['expected']['reference']['resolution']['because'] = 'source_unread'; controls.append(('because outside the closed list', c))
c = copy.deepcopy(u); del c['expected']['reference']['source']; controls.append(('no source with because source_before_coverage', c))
c = copy.deepcopy(u); del c['expected']['reference']['resolution']['coverage']; controls.append(('no coverage with because source_before_coverage', c))
c = copy.deepcopy(u); c['expected']['reference']['resolution']['because'] = 'source_outside_units'; controls.append(('source citation with because source_outside_units', c))
c = copy.deepcopy(u); c['expected']['reference']['resolution']['target_text_in_force_from'] = '1999-1-1'; controls.append(('target_text_in_force_from not a date', c))
for label, doc in controls[-5:]:
    report(f'  refused: {label}', [] if errs('vector.schema.json', doc) else ['accepted'])
m = json.load(open(f'{ROOT}/vectors/nl/ended-before-coverage.json'))
more = []
c = copy.deepcopy(m); c['expected']['reference']['resolution']['printed'] = [{'from': '2002-03-08', 'until': '2022-09-30'}]; more.append(('ended_before_coverage with printed days', c))
c = copy.deepcopy(m); del c['expected']['reference']['resolution']['target_marker_rendition']; more.append(('ended_before_coverage without the marker rendition', c))
c = copy.deepcopy(m); c['expected']['reference']['resolution']['broken_by']['basis'] = 'inferred'
c['expected']['reference']['resolution']['caveats'] = [{'kind': 'act_inferred', 'acts': ['stb-1995-254']}]; more.append(('ended_before_coverage with an inferred act', c))
c = copy.deepcopy(m); r = c['expected']['reference']['resolution']; r['result'] = 'dangling'; del r['case'], r['target_ended_on'], r['broken_by']; more.append(('dangling with a marker rendition', c))
c = copy.deepcopy(m); c['expected']['reference']['words_check'] = {'cites_target': False, 'basis': 'reading', 'by': 'example', 'read_by': {'kind': 'model'}, 'on': '2026-12-10'}; more.append(('words that do not cite the target, with a resolution', c))
c = copy.deepcopy(m); c['expected']['reference']['words_check'] = {'cites_target': True, 'basis': 'mechanical', 'by': 'example', 'read_by': {'kind': 'model'}, 'on': '2026-12-10'}; more.append(('words_check with basis mechanical', c))
for label, doc in more:
    report(f'  refused: {label}', [] if errs('vector.schema.json', doc) else ['accepted'])
print('positive controls, each must be accepted:')
report(f'  accepted: fingerprint written sha256: and lowercase hex, {d[:15]}...', errs('vector.schema.json', v0))
c = copy.deepcopy(m['expected']['reference']); del c['resolution']
c['words_check'] = {'cites_target': False, 'basis': 'reading', 'by': 'example', 'read_by': {'kind': 'model'}, 'on': '2026-12-10', 'note': 'The words cite another article.'}
report('  accepted: reference whose words do not cite the target, with no resolution', errs('reference.schema.json', c))
c = copy.deepcopy(u); del c['expected']['reference']['source']; del c['expected']['reference']['resolution']['source_in_force_from']
c['expected']['reference']['resolution']['because'] = 'source_outside_units'; c['expected']['reference']['resolution']['caveats'] = [{'kind': 'not_authentic', 'authentic_in': ['Staatsblad']}]
report('  accepted: no source with because source_outside_units', errs('vector.schema.json', c))
c = copy.deepcopy(u); del c['expected']['reference']['resolution']['coverage']; c['expected']['reference']['resolution']['because'] = 'target_regulation_unread'; c['expected']['reference']['resolution']['printed'] = []
c['expected']['reference']['resolution']['caveats'] = [{'kind': 'not_authentic', 'authentic_in': ['Staatsblad']}]
report('  accepted: no coverage with because target_regulation_unread', errs('vector.schema.json', c))
print('fault-row controls and replay:')
r = copy.deepcopy(rows[0]); r['kind'] = 'wrongReference'
report('  refused: fault row dangling with kind wrongReference', [] if errs('fault-row.schema.json', r) else ['accepted'])
r = copy.deepcopy(rows[0]); r['undetermined_because'] = 'source_unread'
report('  refused: fault row with undetermined_because outside the closed list', [] if errs('fault-row.schema.json', r) else ['accepted'])
r = next(x for x in rows if x.get('resolution_case') == 'ended_before_coverage').copy(); del r['target_marker_rendition']
report('  refused: fault row ended_before_coverage without the marker rendition', [] if errs('fault-row.schema.json', r) else ['accepted'])
r = copy.deepcopy(m['expected']['reference']['resolution']); del r['target_marker_rendition']
report('  replay gives dangling when the marker is removed', [] if replay(r) == ('dangling', None) else [str(replay(r))])
r = copy.deepcopy(v0['expected']['reference']['resolution']); r['printed'] = [{'from': '2017-03-01', 'until': '2025-01-01'}]
report('  replay differs when P is changed to hold S', [] if replay(r) != ('resolved_at_other_date', 'ended_before_source') else ['same'])
ok = json.load(open(f'{ROOT}/vectors/nl/resolved.json'))['expected']['reference']['resolution']
for b in ('renditions_unread', 'source_outside_units'):
    r = copy.deepcopy(ok); r['because'] = b
    report(f'  replay gives resolved when P holds D, whatever because {b} says', [] if replay(r) == ('resolved', None) else [str(replay(r))])
r = copy.deepcopy(v0['expected']['reference']['resolution']); del r['source_in_force_from']
report('  replay refuses a resolution that needs S and has none', [] if replay(r) == ('invalid', 'source_in_force_from_missing') else [str(replay(r))])
r['because'] = 'source_date_unknown'
report('  replay gives source_date_unknown when the source has no S', [] if replay(r) == ('undetermined', 'source_date_unknown') else [str(replay(r))])
r = copy.deepcopy(u['expected']['reference']['resolution']); r['as_of'] = '2000-01-01'
report('  replay gives source_before_coverage when S and D are both before C', [] if replay(r) == ('undetermined', 'source_before_coverage') else [str(replay(r))])
print('the source day as a boundary (6.5):')
r = copy.deepcopy(v0['expected']['reference']['resolution']); r['printed'] = [{'from': '2017-03-01', 'until': '2023-12-31'}]
report('  replay gives ended_on_source_date when P ends the day before S', [] if replay(r) == ('resolved_at_other_date', 'ended_on_source_date') else [str(replay(r))])
r['printed'] = [{'from': '2017-03-01', 'until': '2023-12-30'}]
report('  replay gives ended_before_source when P ends two days before S', [] if replay(r) == ('resolved_at_other_date', 'ended_before_source') else [str(replay(r))])
r['printed'] = [{'from': '2017-03-01', 'until': '2024-01-01'}]
report('  replay gives ended_after_source when P ends on S', [] if replay(r) == ('resolved_at_other_date', 'ended_after_source') else [str(replay(r))])
c = copy.deepcopy(v0); r = c['expected']['reference']['resolution']; r['case'] = 'ended_on_source_date'; del r['target_ended_on']
report('  refused: ended_on_source_date without target_ended_on', [] if errs('vector.schema.json', c) else ['accepted'])
c = copy.deepcopy(v0); c['expected']['reference']['resolution']['caveats'].append({'kind': 'printed_in_future_text', 'from': '2027-01-01'})
report('  refused: printed_in_future_text without its url', [] if errs('vector.schema.json', c) else ['accepted'])
print('the tag check (6.2):')
for words, number, want in (('art. 22b Sr', '22', False), ('artikel 30a, derde lid', '30a', True), ('Part XV, section 2, of the Convention', '2', True),
                            ('TRIPs-overeenkomst', '1C', False), ('artikelen 107b.', '107B', True), ('Part II thereof', 'II', True), ('artikel 7:11', '11', False)):
    report(f'  {number!r} in {words!r} is {want}', [] if number_in_words(words, number) is want else [str(number_in_words(words, number))])
c = copy.deepcopy(v0); c['expected']['reference']['tag_check'] = {'number_in_words': True, 'basis': 'reading', 'on': '2026-12-11'}
report('  refused: tag_check with basis reading', [] if errs('vector.schema.json', c) else ['accepted'])
c = copy.deepcopy(v0); c['expected']['reference']['tag_check'] = {'number_in_words': 'true', 'basis': 'mechanical', 'on': '2026-12-11'}
report('  refused: tag_check with a string for a boolean', [] if errs('vector.schema.json', c) else ['accepted'])
c = copy.deepcopy(v0); c['expected']['reference']['tag_check'] = {'number_in_words': False, 'basis': 'mechanical', 'on': '2026-12-11'}
report('  accepted: tag_check false beside a resolution', errs('vector.schema.json', c))
r = copy.deepcopy(rows[0]); r['tag_number_in_words'] = 'false'
report('  refused: fault row with tag_number_in_words as a string', [] if errs('fault-row.schema.json', r) else ['accepted'])
print('a value with a trailing line feed, each must be refused:')
c = copy.deepcopy(v0); c['expected']['reference']['source']['fingerprint'] += '\n'; trailing = [('fingerprint', c)]
c = copy.deepcopy(v0); c['expected']['reference']['resolution']['as_of'] += '\n'; trailing.append(('date', c))
c = copy.deepcopy(v0); c['expected']['reference']['source']['jurisdiction'] += '\n'; trailing.append(('jurisdiction code', c))
for label, doc in trailing:
    report(f'  refused: {label} ending in a line feed', [] if errs('vector.schema.json', doc) else ['accepted'])
c = copy.deepcopy(u); del c['expected']['reference']['resolution']['source_in_force_from']
report('  refused: source_before_coverage without S', [] if errs('vector.schema.json', c) else ['accepted'])
print(f'another version than {VERSION}: the schemas accept it, the version line fails it:')
f = copy.deepcopy(form); f['conformance']['standard'] = '0.1.0-alpha.1'
r = copy.deepcopy(rows[0]); r['standard'] = '0.1.0-alpha.1'
c = copy.deepcopy(v0); c['standard'] = '0.1.0-alpha.1'
for label, name, doc, standard in (('formalisation.json', 'formalisation.schema.json', f, f['conformance']['standard']), ('fault row', 'fault-row.schema.json', r, r['standard']),
                                   ('vector', 'vector.schema.json', c, c['standard'])):
    report(f'  {label} naming 0.1.0-alpha.1: passes its schema, fails the version line', errs(name, doc) + ([] if other_version(standard) else ['version line passed']))
print(f'{len(vectors)} vectors, {len(rows)} fault rows, {fails} failure(s), {skips} manifest(s) not checkable')
sys.exit(1 if fails else 0)
