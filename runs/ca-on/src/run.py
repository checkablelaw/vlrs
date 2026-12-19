"""Ontario and Toronto: a trial run under no annex, from the cache, with no network.

    python3 -I -B runs/ca-on/src/run.py

reads his fault files and the e-Laws answers kept under work/cache/ca-on/ (fetch.py), and writes formalisation.json,
results/ and controls/ beside src/. It makes no request: if an address in src/reads.csv is missing from the cache,
it stops before it reads anything and names the command that fills it.
"""
import collections, csv, hashlib, html, json, os, re, sys

os.environ['CAON_OFFLINE'] = '1'
HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import adapt  # noqa: E402
import fetch  # noqa: E402

D = K = '2026-12-19'
STANDARD = '0.1.0-beta.2'
API = 'https://www.ontario.ca/laws/api/v2/legislation'
HIS = 'https://raw.githubusercontent.com/richardsondx/lean-ontario-law/691a99f98085aec315f9a587b594d2715f24e9e5'
HIS_COMMIT = '691a99f98085aec315f9a587b594d2715f24e9e5'
TOR = 'https://raw.githubusercontent.com/richardsondx/lean-toronto-law/118081a92e67fabbe987c52ebf4422f54d8a1535'
TOR_COMMIT = '118081a92e67fabbe987c52ebf4422f54d8a1535'
HIS_FILES = {'faults-internal.csv': '1d2c79e40e54f9e8', 'faults-external.csv': '8e8fc979501a6dc5'}
INSTRUMENTS = {'92b23': 'Building Code Act, 1992', '240163': 'O. Reg. 163/24 (Building Code)', '90p13': 'Planning Act',
               '06c11': 'City of Toronto Act, 2006'}
NOT_AUTHENTIC = {'kind': 'not_authentic', 'authentic_in': [
    'unsettled: no Annex CA-ON. Legislation Act, 2006, s. 34 and 35 (reading): the assented bill and the filed regulation '
    'are official law; a copy from e-Laws is an official copy only in a prescribed form, and the JSON this run reads is '
    'not shown to be one']}
FOUND = {'kind': 'found_in_words', 'by': f'lean-ontario-law tools/generate.py at {HIS_COMMIT[:7]}'}
TORONTO_STOP = ('not fetched: whether the city\'s copyright terms allow a program to download and keep this file is not '
                'settled for this run, so the run made no request for it')
MODEL = {'kind': 'model', 'name': 'Claude Opus 5.5 (claude-opus-5-5)'}


def day(iso):
    if not re.fullmatch(r'\d{4}-\d\d-\d\dT0[45]:00:00\.000Z', iso):
        raise SystemExit(f'STOP: {iso} is not local midnight in Toronto')
    return iso[:10]


def text(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


def tokens(s):
    return re.findall(r'[A-Za-z0-9.:]+', s)


def has_number(words, number):
    return any(t.lower() == number.lower() or t.lower() == number.lower() + '.' for t in tokens(words))


def read_on(url):
    return fetch.meta(url)['fetched_utc'][:10]


def versions(lang, kind, code):
    """The register's versions of one instrument, oldest first: alias, first day, last day (None while current), url."""
    url = f'{API}/{lang}/act-versions/{kind}/{code}'
    d = json.loads(fetch.get(url))
    v = d['aggregations']['all']['versions']
    hits = v['hits']['hits']['hits']
    if len(hits) != v['doc_count']:
        raise SystemExit(f'STOP: {url} lists {len(hits)} of {v["doc_count"]} versions')
    out = []
    for h in hits:
        s = h['_source']
        alias = s['alias'][lang]
        out.append({'alias': alias, 'from': day(s['dateFrom'][lang]),
                    'to': day(s['dateTo'][lang]) if s.get('dateTo') else None,
                    'url': f'{API}/{lang}/doc-search/{alias}'})
    out.sort(key=lambda x: x['from'])
    return out, url, d['_shards']['failed']


_docs = {}
UNNUMBERED = collections.Counter()
HEADING = re.compile(r'([A-Za-z]*?)section(?:-[ef])?')
# The cache does not show what the register's P and S prefixes mean, and the standard has no undetermined reason for it.
UNSETTLED = {'Psection', 'Ssection'}
HEADING_PREFIXES = {'', 'Y', 'Yproc', 'P', 'S'}


def doc(url):
    if url not in _docs:
        body = fetch.get(url)
        _docs[url] = {'sha256': hashlib.sha256(body).hexdigest(), 'meta': json.loads(body)}
    return _docs[url]


def sections(url):
    """Each section number of one version with its class and text. A short section paragraph with no number, such as
    'Idem', is a heading inside the section before it, and so is a Building Code heading such as 'Section 5.7. Surface
    and Ground Water'; any other stops the run, and so does a section heading class outside HEADING_PREFIXES."""
    d = doc(url)
    if 'secs' not in d:
        c = d['meta']['content']
        heads, bad = [], []
        for m in re.finditer(r'<p class="([^"]*)"', c):
            h = HEADING.fullmatch(m.group(1))
            if not h or h.group(1).endswith('sub'):
                continue
            if h.group(1) not in HEADING_PREFIXES:
                raise SystemExit(f'STOP: section heading class {m.group(1)!r} is not known, in {url}')
            first = text(c[m.start():c.find('</p>', m.start())])
            if not first:
                continue
            n = re.match(r'(\d+(?:\.\d+)*[A-Z]?\.?(?:\s?-\s?\d+(?:\.\d+)*)?)\.?(?:\s|$)', first)
            if n:
                heads.append((m.start(), h.group(1) + 'section', re.sub(r'\.?\s?-\s?', '-', n.group(1)).rstrip('.')))
            elif len(first.split()) <= 3 and not re.search(r'\d', first) or re.match(r'Section \d+(?:\.\d+)*\. ', first):
                UNNUMBERED[url] += 1
            else:
                bad.append(first[:60])
        if not heads or bad:
            raise SystemExit(f'STOP: {len(bad)} section paragraphs without a leading number in {url}: {bad[:3]}')
        secs, pos = collections.defaultdict(list), collections.defaultdict(list)
        for i, (s, k, n) in enumerate(heads):
            e = heads[i + 1][0] if i + 1 < len(heads) else len(c)
            secs[n].append((k, text(c[s:e])))
            pos[n].append((k, s, e))
        d['secs'], d['pos'] = secs, pos
    return d['secs']


def span(url, number):
    """The bytes of the served document that hold the one section `number` prints: the JSON string of its HTML, from
    its heading to the next. Stops unless the string decodes to the content the run reads."""
    sections(url)
    d = doc(url)
    found = [(s, e) for k, s, e in d['pos'].get(number, []) if k == 'section']
    if len(found) != 1:
        raise SystemExit(f'STOP: {len(found)} printed sections {number} in {url}')
    body, c = fetch.get(url), d['meta']['content']
    for m in re.finditer(rb'"content"\s*:\s*"', body):
        at, i = [], m.end()
        while body[i] != 0x22:
            at.append(i)
            if body[i] == 0x5C:
                if body[i + 1] == 0x75:
                    u = int(body[i + 2:i + 6], 16)
                    i += 12 if 0xD800 <= u < 0xDC00 else 6
                else:
                    i += 2
            else:
                i += 1 if body[i] < 0x80 else 2 if body[i] < 0xE0 else 3 if body[i] < 0xF0 else 4
        if json.loads(body[m.end() - 1:i + 1]) == c and len(at) == len(c):
            at.append(i)
            return {'start': at[found[0][0]], 'end': at[found[0][1]]}
    raise SystemExit(f'STOP: the content of {url} is not found as one JSON string in the bytes served')


def unit(url, number):
    found = sections(url).get(number, [])
    unsettled = sorted({k for k, _ in found if k in UNSETTLED})
    if unsettled:
        raise SystemExit(f'STOP: section {number} in {url} has class {unsettled}; the cache does not show what it means')
    return found


def state(sec_list):
    """printed, marker, or absent, for one number in one version. Text not yet in force (class Y...) prints nothing."""
    live = [t for k, t in sec_list if k == 'section']
    if not live:
        return 'absent'
    if all(re.match(r'^[\d.]+ (Repealed|Revoked|Abrogé|Abrogés|Abrogée|Abrogées)\b', t) for t in live):
        return 'marker'
    return 'printed'


def resolve(lang, kind, code, site, target):
    vs, vurl, failed = versions(lang, kind, code)
    named = len(vs)
    unread = [v['alias'] for v in vs if not os.path.exists(fetch.path(v['url']) + '.json')]
    if unread and unread[-1] == vs[-1]['alias']:
        raise SystemExit(f'STOP: the current version of {kind}/{code} ({lang}) is not in the cache')
    vs = [v for v in vs if v['alias'] not in unread]
    cur = vs[-1]
    C = vs[0]['from']
    src = site.split(':', 1)[1] if site.startswith('body:') else None
    caveats = [NOT_AUTHENTIC, {'kind': 'windows_as_stated_now', 'manifest_read_on': read_on(vurl)},
               {'kind': 'publisher_hash_absent'}]
    r = {'register': 'e-laws', 'jurisdiction': 'ca-on', 'as_of': D, 'as_known_on': K, 'source_regulation': f'{kind}/{code}',
         'source_rendition': cur['alias'], 'source_fingerprint': 'sha256:' + doc(cur['url'])['sha256'],
         'target_regulation': f'{kind}/{code}', 'target_unit': f'section {target}', 'coverage_from': C,
         'reads': [{'url': vurl, 'read': read_on(vurl)}] + [{'url': v['url'], 'read': read_on(v['url'])} for v in vs],
         'versions_held': len(vs)}
    notes = []
    if failed:
        notes.append(f'the register\'s version list reports {failed} failed search shard (index \'note\'); it lists all '
                     f'{named} versions its own count gives')
    if src is None:
        r.update(resolution='undetermined', undetermined_because='source_outside_units', caveats=caveats)
        return r, notes
    r['source_unit'] = f'section {src}'
    words_in = []
    for v in vs:
        found = [t for k, t in unit(v['url'], src) if k == 'section' and has_number(t, target)]
        words_in.append(found[0] if found else None)
    w = unit(cur['url'], src)
    words = words_in[-1]
    r['tag_number_in_words'] = words is not None
    if words:
        i = next(m.start() for m in re.finditer(r'[A-Za-z0-9.:]+', words) if has_number(m.group(0), target))
        r['words'] = words[max(0, i - 80):i + 120]
        after = words[i:i + 160]
        if re.match(r'^[\d.]+[^.;]{0,70}? (of (the )?(old )?[A-Z][^.;]{0,90}?\b(Act|Code)\b|de (la |l’)(Loi|Code)\b)', after):
            notes.append('the words after the number name another Act (pattern by program, not read)')
        k = len(vs) - 1
        while k > 0 and words_in[k - 1]:
            k -= 1
        if k > 0:
            r['words_in_source_from'] = vs[k]['from']
        elif not unread:
            notes.append(f'the words stand in section {src} in every version held, from {C}')
    elif w:
        notes.append(f'no token in the words of section {src} equals {target}')
    else:
        notes.append(f'the current version prints no section {src}')
    if cur is vs[0]:
        r['source_coverage_from'] = C
    else:
        r['source_in_force_from'] = cur['from']
        caveats.append({'kind': 'source_date_from_rendition'})
    caveats.append(FOUND)
    S = r.get('source_in_force_from')
    states = [state(unit(v['url'], target)) for v in vs]
    P = [(v['from'], v['to'] or D) for v, s in zip(vs, states) if s == 'printed']
    marks = [v for v, s in zip(vs, states) if s == 'marker']
    r['printed'] = [{'from': a, 'to': b} for a, b in P]
    if unread:
        caveats.append({'kind': 'renditions_unread', 'renditions': unread})
    if states[-1] == 'printed':
        r['resolution'] = 'resolved'
        r['target_last_rendition'] = cur['alias']
    elif unread:
        r.update(resolution='undetermined', undetermined_because='renditions_unread')
        notes.append(f'{len(unread)} earlier versions are named and not read in this run')
    elif P:
        last = max(P)
        ended = vs[[v['from'] for v in vs].index(last[0]) + 1]['from']
        r.update(resolution='resolved_at_other_date', target_last_rendition=[v['alias'] for v in vs if v['from'] == last[0]][0])
        if S is None:
            r.update(resolution='undetermined', undetermined_because='source_date_unknown')
        elif any(a <= S <= b for a, b in P):
            r.update(resolution_case='ended_after_source', target_ended_on=ended, held_from=S,
                     held_until=max(b for a, b in P if a <= S))
        elif all(b < S for a, b in P):
            r.update(resolution_case='ended_on_source_date' if ended == S else 'ended_before_source', target_ended_on=ended)
        else:
            r.update(resolution_case='printed_after_source')
    elif marks:
        r.update(resolution='resolved_at_other_date', resolution_case='ended_before_coverage',
                 target_marker_rendition=marks[0]['alias'], target_ended_on=marks[0]['from'])
        if marks[0]['from'] == C:
            caveats.append({'kind': 'ended_on_coverage_start', 'coverage_from': C})
    else:
        r['resolution'] = 'dangling'
    r['caveats'] = caveats
    return r, notes


def explain(r, notes):
    t = r['target_unit']
    n = r['versions_held']
    if r['resolution'] == 'dangling':
        s = f"none of the {n} versions of {r['target_regulation']} held, from {r['coverage_from']}, prints or marks {t}"
    elif r['resolution'] == 'resolved':
        s = f"{t} is printed in {r['source_rendition']} on {D}"
    elif r['resolution'] == 'resolved_at_other_date':
        s = f"{t} is printed in {', '.join(p['from'] + ' to ' + p['to'] for p in r['printed'])}, not on {D}"
    else:
        s = f"undetermined: {r.get('undetermined_because')}"
    return '. '.join([s] + notes)


def his_rows():
    m = json.load(open(os.path.join(HERE, 'maps', 'richardsondx-faults.json'), encoding='utf-8'))
    rows, pins = [], []
    for name, pin in HIS_FILES.items():
        url = f'{HIS}/results/{name}'
        data = fetch.get(url)
        sha = hashlib.sha256(data).hexdigest()
        if not sha.startswith(pin):
            raise SystemExit(f'STOP: {name} at {HIS_COMMIT[:7]} has sha256 {sha}, not {pin}...')
        pins.append({'name': f'lean-ontario-law, {name}', 'url': 'https://github.com/richardsondx/lean-ontario-law',
                     'commit': HIS_COMMIT, 'file': f'results/{name}', 'sha256': sha, 'retrieved': read_on(url)})
        rows += adapt.adapt(m, data, name, 'ca-on')
    return rows, pins


def dated_reference():
    """O. Reg. 163/24, s. 2 (1) names O. Reg. 332/12 as it read on 2024-12-31. Written by a model, MODEL."""
    words = 'Ontario Regulation 332/12 (Building Code) made under the Act, as it read on December 31, 2024'
    src, surl, _ = versions('en', 'regulation', '240163')
    tgt, turl, _ = versions('en', 'regulation', '120332')
    table = []
    for v in src:
        t = text(doc(v['url'])['meta']['content'])
        on_or = 'is made on or before March 31, 2025' in t
        bare = bool(re.search(r'is made before March 31, 2025', t))
        table.append({'version': v['alias'], 'from': v['from'], 'to': v['to'] or '', 'words_present': words in t,
                      'on_or_before': on_or, 'before': bare, 'updated_at': doc(v['url'])['meta']['updatedAt'],
                      'sha256': doc(v['url'])['sha256']})
    held = [v for v in tgt if v['from'] <= '2024-12-31' <= (v['to'] or D)]
    if len(held) != 1:
        raise SystemExit(f'STOP: {len(held)} versions of O. Reg. 332/12 hold 2024-12-31')
    h = held[0]
    row = {'id': 'ca-on-dated-0001', 'basis': 'mechanical', 'asserted': 'reader',
           'read_by': {**MODEL, 'on': D},
           'citation': 'O. Reg. 163/24 (Building Code), s. 2 (1)', 'official_url': 'https://www.ontario.ca/laws/regulation/240163',
           'words': words, 'target_citation': 'O. Reg. 332/12 (Building Code), as it read on December 31, 2024',
           'as_of': '2024-12-31', 'as_known_on': K, 'register': 'e-laws', 'jurisdiction': 'ca-on',
           'source_regulation': 'regulation/240163', 'source_rendition': src[-1]['alias'],
           'source_fingerprint': 'sha256:' + doc(src[-1]['url'])['sha256'], 'source_unit': 'section 2 (1)',
           'target_regulation': 'regulation/120332', 'coverage_from': h['from'], 'versions_held': 1, 'versions_named': len(tgt),
           'outside_core': 'act_level_reference',
           'dated_check': {'day': '2024-12-31', 'served': h is not None, 'rendition': h and h['alias'],
                           'from': h and h['from'], 'to': h and h['to'], 'fingerprint': h and 'sha256:' + doc(h['url'])['sha256'],
                           'bytes': h and fetch.meta(h['url'])['bytes'], 'updated_at': h and doc(h['url'])['meta']['updatedAt'],
                           'register_note': h and text(doc(h['url'])['meta']['comments']['pnote'])},
           'source_versions': table,
           'caveats': [NOT_AUTHENTIC, {'kind': 'windows_as_stated_now', 'manifest_read_on': read_on(turl)},
                       {'kind': 'publisher_hash_absent'}],
           'reads': [{'url': surl, 'read': read_on(surl)}, {'url': turl, 'read': read_on(turl)}]
           + [{'url': v['url'], 'read': read_on(v['url'])} for v in src] + [{'url': h['url'], 'read': read_on(h['url'])}],
           'standard': STANDARD,
           'explanation': 'written by a model, named in read_by, from the words of s. 2 (1); the dated check is mechanical. '
           'A whole regulation as it read on a day is no unit, so core 6.5 gives no result; the row states what the register serves'}
    if not all(x['words_present'] for x in table):
        raise SystemExit('STOP: the words of s. 2 (1) are not in every version of O. Reg. 163/24')
    return row, table


def toronto():
    m = json.load(open(os.path.join(HERE, 'maps', 'richardsondx-source-record.json'), encoding='utf-8'))
    url = f'{TOR}/docs/813-12f.json'
    row = adapt.adapt(m, fetch.get(url), '813-12f.json', 'ca-on')[0]
    row.update(his_commit=TOR_COMMIT, his_file='docs/813-12f.json', his_read_on=read_on(url), pdf=TORONTO_STOP,
               sha256_compared=False, citations_found=None,
               explanation='source_fingerprint and source_edition are carried as his record states them and are not '
               'compared: the run did not fetch the city\'s PDF, so no citation in § 813-12 was looked for')
    return row


def controls():
    """Targets the register prints on D must come out resolved; a made-up number must not."""
    cases = [('sound', 'statute/92b23', 'body:17.1', '8'), ('sound', 'statute/06c11', 'body:114.2', '113'),
             ('seeded', 'statute/92b23', 'body:17.1', '8zq'), ('seeded', 'statute/06c11', 'body:114.2', '113zq')]
    out = []
    for n, (what, chapter, site, target) in enumerate(cases, 1):
        kind, code = chapter.split('/')
        r, notes = resolve('en', kind, code, site, target)
        x = {'id': f'ca-on-ctl-{what}-{n:02d}', 'basis': 'mechanical', 'control': what,
             'expected': 'resolved' if what == 'sound' else 'not resolved',
             'citation': f'{INSTRUMENTS[code]}, s. {site[5:]}', 'official_url': f'https://www.ontario.ca/laws/{chapter}',
             'target_citation': f'{INSTRUMENTS[code]}, s. {target}', 'asserted': 'program' if what == 'sound' else 'reader',
             'read_by': {**MODEL, 'on': D}, 'standard': STANDARD}
        x.update(r)
        if what == 'seeded':
            x['caveats'] = [c for c in x['caveats'] if c['kind'] != 'found_in_words']
        x['explanation'] = explain(r, notes)
        x['passed'] = (r['resolution'] == 'resolved') == (what == 'sound')
        out.append(x)
    return out


def parser_controls():
    """Sections the parser once skipped, printed in no class it read, must be found in their version under their own class."""
    cases = [('statute', '06c11', 'v2', '51.1', 'Yprocsection-e'), ('regulation', '120332', 'v38', '1.3.3.4', 'Psection-e'),
             ('regulation', '120332', 'v38', '11.1.2.1', 'Ssection-e')]
    out = []
    for n, (kind, code, ver, number, cls) in enumerate(cases, 5):
        v = next(x for x in versions('en', kind, code)[0] if x['alias'] == f'{kind}/{code}/{ver}')
        kinds = [k for k, _ in sections(v['url']).get(number, [])]
        found = HEADING.fullmatch(cls).group(1) + 'section' in kinds
        old = any(k in ('section', 'Ysection') for k in kinds)
        out.append({'id': f'ca-on-ctl-parser-{n:02d}', 'basis': 'mechanical', 'control': 'parser', 'expected': 'found',
                    'version': v['alias'], 'url': v['url'], 'read': read_on(v['url']), 'unit': f'section {number}',
                    'class': cls, 'found': found, 'classes_found': kinds, 'old_parser_read_it': old,
                    'passed': found and not old})
    return out


def as_reference(x):
    """An undetermined row in the shape of reference.schema.json. What that shape has no place for stays in the
    row's line of results/references.csv, under the same id."""
    if x.get('resolution') != 'undetermined' or not x['source_unit'].startswith('section ') or not x['target_unit'].startswith('section '):
        raise SystemExit(f"STOP: {x['id']} is not an undetermined row between two sections")
    kind, code = x['source_regulation'].split('/')
    vs = versions('fr' if kind == 'loi' else 'en', kind, code)[0]
    v = next(v for v in vs if v['alias'] == x['source_rendition'])
    number = lambda u: u.split(' ', 1)[1]
    source = {'register': x['register'], 'jurisdiction': x['jurisdiction'], 'regulation': x['source_regulation'],
              'rendition': x['source_rendition'], 'unit': {'kind': 'section', 'number': number(x['source_unit'])},
              'fingerprint': x['source_fingerprint'], 'span': span(v['url'], number(x['source_unit'])),
              'in_force': {'from': v['from'], **({'until': v['to']} if v['to'] else {})},
              'as_of': x['as_of'], 'as_known_on': x['as_known_on'], 'basis': x['basis']}
    resolution = {'result': 'undetermined', 'because': x['undetermined_because'], 'as_of': x['as_of'],
                  'as_known_on': x['as_known_on']}
    resolution.update({k: x[k] for k in ('source_in_force_from', 'source_coverage_from', 'reads') if k in x})
    resolution.update(coverage={'from': x['coverage_from'], 'held': x['versions_held'], 'named': len(vs)},
                      printed=x['printed'], caveats=x['caveats'], basis=x['basis'])
    return {'id': x['id'], 'source': source,
            'target': {'register': x['register'], 'regulation': x['target_regulation'],
                       'unit': {'kind': 'section', 'number': number(x['target_unit'])}},
            'asserted': x['asserted'],
            'tag_check': {'number_in_words': x['tag_number_in_words'], 'basis': 'mechanical', 'on': x['as_known_on']},
            'resolution': resolution}


def main():
    lack = fetch.missing()
    if lack:
        sys.exit(f'run.py: {len(lack)} of {len(fetch.listed())} addresses in src/reads.csv are not in work/cache/ca-on/. '
                 f'Fill it first, from the folder that holds runs/: {fetch.FILL}')
    rows, pins = his_rows()
    mine = [x for x in rows if x['source_regulation'].split('/', 1)[1] in INSTRUMENTS]
    faults, refs = [], []
    for x in mine:
        lang, kind = ('en', 'statute') if x['his_row']['group'].startswith('en') else ('fr', 'loi')
        code = x['source_regulation'].split('/', 1)[1]
        x['his_commit'] = HIS_COMMIT
        x['standard'] = STANDARD
        x['citation'] = f"{INSTRUMENTS[code]} ({lang}), s. {x['his_row']['site'][5:]}" if x['his_row']['site'].startswith('body:') \
            else f"{INSTRUMENTS[code]} ({lang}), {x['his_row']['site']}"
        if x['his_file'] == 'faults-external.csv':
            x.update(as_of=D, as_known_on=K, outside_core='act_level_reference',
                     explanation='his target names an Act or a phrase, not a unit, so core 6.5 gives no result; '
                     'no register page was read for this row')
            for k in ('family', 'kind'):
                x.pop(k)
            refs.append(x)
            continue
        r, notes = resolve(lang, kind, code, x['his_row']['site'], x['his_row']['target'])
        x.update(r)
        x['target_citation'] = f"{INSTRUMENTS[code]} ({lang}), s. {x['his_row']['target']}"
        x['explanation'] = explain(r, notes)
        x['his_kind'] = x.pop('kind')
        if r['resolution'] in ('dangling', 'resolved_at_other_date'):
            x['kind'] = 'danglingRef' if r['resolution'] == 'dangling' else 'refToInactive'
            faults.append(x)
        else:
            x.pop('family')
            refs.append(x)
    dated, table = dated_reference()
    refs.append(dated)
    ctl = controls()
    pctl = parser_controls()
    tor = toronto()

    out = os.path.join(RUN, 'results')
    os.makedirs(out, exist_ok=True)
    order = lambda x: x['id']
    adapt.write_rows(os.path.join(out, 'faults'), sorted(faults, key=order))
    undetermined = sorted((x for x in refs if x.get('resolution') == 'undetermined'), key=order)
    outside = sorted((x for x in refs if 'outside_core' in x), key=order)
    if len(undetermined) + len(outside) != len(refs):
        raise SystemExit('STOP: a reference row is neither undetermined nor outside the core')
    with open(os.path.join(out, 'references.jsonl'), 'w', encoding='utf-8') as f:
        for x in undetermined:
            f.write(json.dumps(as_reference(x), ensure_ascii=False) + '\n')
    adapt.write_csv(os.path.join(out, 'references.csv'), undetermined)
    adapt.write_csv(os.path.join(out, 'not-faults.csv'), outside)
    adapt.write_csv(os.path.join(out, 'sources.csv'), [tor])
    with open(os.path.join(out, 'o-reg-163-24-versions.csv'), 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, list(table[0]), lineterminator='\n')
        w.writeheader()
        w.writerows(table)
    cdir = os.path.join(RUN, 'controls')
    os.makedirs(cdir, exist_ok=True)
    seeded = [{**x, 'family': 'reference', 'kind': 'danglingRef'} for x in ctl if x['control'] == 'seeded']
    adapt.write_rows(os.path.join(cdir, 'seeded'), seeded)
    adapt.write_csv(os.path.join(cdir, 'sound.csv'), [x for x in ctl if x['control'] == 'sound'])
    adapt.write_csv(os.path.join(cdir, 'parser.csv'), pctl)
    with open(os.path.join(cdir, 'controls.json'), 'w', encoding='utf-8') as f:
        json.dump({w: {'n': sum(1 for x in ctl if x['control'] == w), 'passed': sum(1 for x in ctl if x['control'] == w and x['passed']),
                       'results': dict(collections.Counter(x['resolution'] for x in ctl if x['control'] == w))}
                   for w in ('sound', 'seeded')}, f, indent=2)
        f.write('\n')
    if not all(x['passed'] for x in ctl + pctl):
        raise SystemExit('STOP: a control did not pass: ' + ', '.join(x['id'] for x in ctl + pctl if not x['passed']))

    every = faults + [x for x in refs if x['id'] != dated['id']]
    count = lambda xs, k: dict(sorted(collections.Counter(x.get(k) or x.get('outside_core') for x in xs).items()))
    summary = {'standard': STANDARD, 'as_of': D, 'as_known_on': K, 'faults': len(faults),
               'by_family': dict(collections.Counter(x['family'] for x in faults)),
               'by_kind': dict(collections.Counter(x['kind'] for x in faults)),
               'by_basis': dict(collections.Counter(x['basis'] for x in faults)),
               'his_rows_read': len(mine),
               'his_rows_by_instrument_and_file': dict(sorted(collections.Counter(
                   f"{x['source_regulation']} {x['his_file']}" for x in mine).items())),
               'resolutions': dict(sorted(collections.Counter(x['resolution'] for x in every if 'resolution' in x).items())),
               'undetermined_because': count([x for x in every if x.get('resolution') == 'undetermined'], 'undetermined_because'),
               'outside_core': dict(collections.Counter(x['outside_core'] for x in refs if 'outside_core' in x)),
               'dated_reference': {'id': dated['id'], 'served_on_day': dated['dated_check']['served'],
                                   'rendition': dated['dated_check']['rendition']},
               'toronto': {'rows': 1, 'pdf': 'not fetched'},
               'controls': {w: f"{sum(1 for x in ctl if x['control'] == w and x['passed'])} of {sum(1 for x in ctl if x['control'] == w)}"
                            for w in ('sound', 'seeded')} | {'parser': f"{sum(x['passed'] for x in pctl)} of {len(pctl)}"}}
    summary['rows'] = sum(summary['resolutions'].values()) + sum(summary['outside_core'].values())
    summary['review'] = ('Not reviewed. No person has read any row, and every result is mechanical. One reference, '
                         f"{dated['id']}, was written by a model from the words of O. Reg. 163/24, s. 2 (1), and is marked so.")
    with open(os.path.join(out, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write('\n')

    form = {'jurisdiction': 'ca-on', 'scope': ['statutes', 'regulations', 'municipal by-laws'], 'as_of': D, 'as_known_on': K,
            'sources': pins + [
                {'name': 'lean-toronto-law, source record', 'url': 'https://github.com/richardsondx/lean-toronto-law',
                 'commit': TOR_COMMIT, 'file': 'docs/813-12f.json',
                 'sha256': hashlib.sha256(fetch.get(f'{TOR}/docs/813-12f.json')).hexdigest(),
                 'retrieved': read_on(f'{TOR}/docs/813-12f.json')},
                {'name': 'Ontario e-Laws, consolidated statutes and regulations, current and historical versions',
                 'register': 'e-laws', 'url': 'https://www.ontario.ca/laws', 'retrieved': D,
                 'note': 'Read through the JSON the site itself calls, /laws/api/v2/legislation, which is not documented. '
                         'Each row names the sha256 of the bytes served for its version, and every page read.'}],
            'levels': ['references'], 'prover': 'none (version lookups)', 'results': 'results/',
            'licence': {'code': 'Apache-2.0', 'data': 'CC0-1.0, except his locators (MIT) and the register\'s words (see LICENSE.md)'},
            'coverage': [{'regulation': f'{k}/{c} ({l})', 'from': read[0]['from'], 'held': len(read), 'named': len(vs)}
                         for l, k, c in (('en', 'statute', '92b23'), ('en', 'statute', '06c11'), ('fr', 'loi', '06c11'),
                                         ('fr', 'loi', '90p13'), ('en', 'regulation', '240163'), ('en', 'regulation', '120332'))
                         for vs in [versions(l, k, c)[0]]
                         for read in [[v for v in vs if os.path.exists(fetch.path(v['url']) + '.json')]]]}
    with open(os.path.join(RUN, 'formalisation.json'), 'w', encoding='utf-8') as f:
        json.dump(form, f, ensure_ascii=False, indent=2)
        f.write('\n')
    print(json.dumps(summary, ensure_ascii=False))


if __name__ == '__main__':
    main()
