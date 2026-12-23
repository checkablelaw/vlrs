"""A pilot of 60 of lean-ch-law's reference faults, each read against Fedlex's consolidations (German text).

    python3 -I -B runs/ch/src/run.py      # FEDLEX_OFFLINE=1 replays from the cache only

Reads <work>/sources/lean-ch-law/results/faults.csv, draws 60 of its reference rows with random.Random(20261211).sample,
and writes input.csv, pilot.csv and results/ beside src/. D is lean-ch-law's snapshot date, 2026-12-08; K is 2026-12-11.

A version of an act is the consolidation Fedlex says applies from dateApplicability to dateEndApplicability.
A unit is printed in a version when its element holds words other than its number, heading and footnotes; a repealed
unit is printed as '...' with a footnote. S is the start of the earliest version from which the source unit has its
words on D without a break, found by binary search. A target's end is found the same way. Both searches assume that a
unit's text, once changed, doesn't come back, and that a target is printed in one unbroken run of versions.

their_id is lean-ch-law's own id for the finding, by finding_id in its tools/export_results.py (582bc8a). It is kept
only where lean-ch-law's results/faults.csv at IDS_COMMIT lists it, and is empty otherwise.
"""
import csv
import datetime
import hashlib
import html
import json
import os
import random
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import fedlex as F  # noqa: E402

PILOT_D, FULL_D, K, SEED, N = '2026-12-08', '2026-12-11', '2026-12-11', 20261211, 60
FULL_COMMIT = '1891a1c3f0ce0a71ee5aaf1029f02d84462d35bf'
IDS_COMMIT = 'dd69f8a0a01aa869ec7308782bd686bb6fdb2f80'
D = FULL_D
HERE = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
DEU = 'http://publications.europa.eu/resource/authority/language/DEU'
_acts, _versions, _xml, _end_from_applicability = {}, {}, {}, set()


def acts(sr):
    """Every consolidated act Fedlex files under this SR number, with its dates.

    An act's end is its dateNoLongerInForce. Where Fedlex states none, it is the day after the act's own dateEndApplicability,
    and the act is listed in _end_from_applicability.
    """
    if sr not in _acts:
        r, rows = F.sparql('SELECT DISTINCT ?act ?dateEntry ?dateEnd ?dateEndApp WHERE { ?act a jolux:ConsolidationAbstract . '
                           '?act jolux:classifiedByTaxonomyEntry ?tax . ?tax skos:notation ?sr . FILTER(STR(?sr) = "%s") '
                           'OPTIONAL { ?act jolux:dateEntryInForce ?dateEntry } OPTIONAL { ?act jolux:dateNoLongerInForce ?dateEnd } '
                           'OPTIONAL { ?act jolux:dateEndApplicability ?dateEndApp } }' % sr)
        found = set()
        for x in rows:
            end = x.get('dateEnd', '')[:10]
            if not end and x.get('dateEndApp'):
                end = (datetime.date.fromisoformat(x['dateEndApp'][:10]) + datetime.timedelta(days=1)).isoformat()
                _end_from_applicability.add(x['act'])
            found.add((x['act'], x.get('dateEntry', '')[:10], end))
        _acts[sr] = (r['url'], sorted(found))
    return _acts[sr]


def versions(act):
    """[(dateApp, dateEnd, xmlUrl)], one per version, the highest manifestation number of its German XML."""
    if act not in _versions:
        r, rows = F.sparql('SELECT DISTINCT ?dateApp ?dateEnd ?xmlUrl WHERE { ?cons jolux:isMemberOf <%s> . '
                           '?cons jolux:dateApplicability ?dateApp . OPTIONAL { ?cons jolux:dateEndApplicability ?dateEnd } '
                           '?cons jolux:isRealizedBy ?expr . ?expr jolux:language <%s> . ?expr jolux:isEmbodiedBy ?manif . '
                           '?manif jolux:userFormat <https://fedlex.data.admin.ch/vocabulary/user-format/xml> . '
                           '?manif jolux:isExemplifiedBy ?xmlUrl . }' % (act, DEU))
        best = {}
        for x in rows:
            rev = int(re.search(r'-(\d+)\.xml$', x['xmlUrl']).group(1)) if re.search(r'-(\d+)\.xml$', x['xmlUrl']) else 0
            k = x['dateApp'][:10]
            if k not in best or rev > best[k][0]:
                best[k] = (rev, x.get('dateEnd', '')[:10], x['xmlUrl'])
        _versions[act] = (r['url'], [(k, v[1], v[2]) for k, v in sorted(best.items())])
    return _versions[act]


def on(vs, day):
    """The index of the version that applies on day, or None."""
    for i, (a, e, _) in enumerate(vs):
        if a <= day and (not e or e >= day):
            return i
    return None


LETTER = re.compile(r'(<item\b[^>]*>\s*)<num\b[^>]*/>(\s*<p\b[^>]*>)\s*([a-z](?:bis|ter|quater|quinquies|sexies)?\.)'
                    r'((?:\s|<authorialNote\b.*?</authorialNote>)*</p>)', re.S)
ARTICLE = re.compile(r'<p\b[^>]*>\s*<b>Art\.\s*(\d+[a-z]?)</b>(\s[^<]*)</p>\s*</content>\s*</paragraph>(?=\s*<paragraph\b)')


def repair(text):
    """Fedlex's XML with each number that stands in the text moved to where the program reads numbers.

    A letter: <num/><p>a.</p>. Fedlex also leaves <num/> empty for dashes and table cells, so a letter counts only as
    the whole paragraph. An article: <p><b>Art. 2</b> Dauer</p> at the end of the paragraph before it, inside Art. 1.
    """
    text = LETTER.sub(r'\1<num>\3</num>\2\4', text)
    # A pattern such as <num[^>]*>(.*?)</num> reads on from <num/> to the next </num>.
    text = re.sub(r'<num\b[^>]*/>', '<num></num>', text)

    def split(m):
        eid = 'art_' + re.sub(r'(\d)([a-z])', r'\1_\2', m.group(1))
        before = text[:m.start()]
        if f'eId="{eid}"' in text or before.rfind('<article') < before.rfind('</article>'):
            return m.group(0)
        return (f'</content></paragraph></article><article eId="{eid}"><num><b>Art. {m.group(1)}</b></num>'
                f'<heading>{m.group(2).strip()}</heading>')
    return ARTICLE.sub(split, text)


def doc(url, calls):
    calls.append(url)
    if url not in _xml:
        r = F.get(url)
        _xml[url] = {**r, 'text': repair(r['text'])}
    return _xml[url]


def plain(x):
    x = re.sub(r'<authorialNote\b.*?</authorialNote>', ' ', x, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()


def notes(x):
    return [re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', n))).strip()
            for n in re.findall(r'<authorialNote\b.*?</authorialNote>', x or '', re.S)]


def element(text, start):
    """The whole element that opens at start, by counting its own tag name."""
    tag = re.match(r'<([A-Za-z]+)', text[start:]).group(1)
    depth, pos = 0, start
    for m in re.finditer(r'<(/?)%s\b[^>]*?(/?)>' % tag, text[start:]):
        if m.group(2):
            continue
        depth += -1 if m.group(1) else 1
        if depth == 0:
            return text[start:start + m.end()]
        pos = m.end()
    return text[start:]


MONTHS = {'jan': 1, 'febr': 2, 'feb': 2, 'märz': 3, 'april': 4, 'mai': 5, 'juni': 6, 'juli': 7, 'aug': 8, 'sept': 9, 'okt': 10, 'nov': 11, 'dez': 12}


def german_date(s):
    m = re.match(r'(\d{1,2})\. (\S+?)\.? (\d{4})', s)
    mo = MONTHS.get(m.group(2).lower()) if m else None
    return f'{m.group(3)}-{mo:02d}-{int(m.group(1)):02d}' if mo else ''


def designation(num):
    n = re.sub(r'^Art\s*\.', '', plain(num).strip()).strip().rstrip('.').strip()
    return re.sub(r'\s+', '', n).lower()


def articles(text, numbers):
    """The article elements whose printed number is one of numbers, or whose number is a range that holds one of them."""
    out = []
    for m in re.finditer(r'<article\b[^>]*>', text):
        nm = re.search(r'<num>(.*?)</num>', text[m.start():m.start() + 4000], re.S)
        if not nm:
            continue
        d = designation(nm.group(1))
        parts = re.split(r'[-–]|und', d)
        if d in numbers or any(p in numbers for p in parts):
            out.append(element(text, m.start()))
    return out


CONTAINERS = 'book|part|title|subtitle|chapter|subchapter|section|subsection|division|level'
HEAD_END = re.compile(r'<(?:article|paragraph|content|blockList|list|item|%s)\b' % CONTAINERS)


def head_notes(text, art_start, containers=True, article=True):
    """The notes on the article's own number and heading, and on the heading of every part, title, chapter or level that holds it.

    A container's note can date only its heading: a chapter heading inserted in 2017 can sit above an article of 1995."""
    stack = []
    for m in re.finditer(r'<(/?)(?:%s)\b[^>]*?(/?)>' % CONTAINERS, text[:art_start]):
        if m.group(2):
            continue
        if m.group(1):
            if stack:
                stack.pop()
        else:
            stack.append(m.start())
    out = []
    for s in (stack if containers else []) + ([art_start] if article else []):
        nxt = HEAD_END.search(text, s + 1)
        out += notes(text[s:nxt.start() if nxt else len(text)])
    return out


def last_note(part):
    """The note that closes part, followed only by closing tags: Fedlex puts the note of an inserted or reworded paragraph at its end."""
    found = list(re.finditer(r'<authorialNote\b.*?</authorialNote>', part or '', re.S))
    return [found[-1].group(0)] if found and re.fullmatch(r'(?:\s|</[^>]+>)*', part[found[-1].end():]) else []


def article_by_eid(text, eid):
    m = re.search(r'<article\b[^>]*\beId="%s"[^>]*>' % re.escape(eid), text)
    return element(text, m.start()) if m else None


def sub(art, path):
    """The part of an article whose printed numbers, from the outside in, are path ('1/g', '2bis', 'o/2')."""
    if not path:
        return art
    want = [p.lower() for p in path.split('/')]
    for m in re.finditer(r'<(paragraph|item|point|subparagraph|level)\b[^>]*\beId="([^"]+)"[^>]*>', art):
        eid = m.group(2)
        chain, nums = eid.split('/'), []
        for k in range(1, len(chain)):
            e = re.search(r'\beId="%s"[^>]*>\s*<num[^>]*>(.*?)</num>' % re.escape('/'.join(chain[:k + 1])), art, re.S)
            if e:
                nums.append(designation(e.group(1)))
        if nums == want:
            return element(art, m.start())
    return None


def printed(part):
    if not part:
        return False
    body = re.sub(r'<(num|heading)\b.*?</\1>', ' ', part, flags=re.S)
    words = re.findall(r'[A-Za-zÄÖÜäöüß]{2,}', plain(body))
    return bool(words) and words != ['Aufgehoben']


def unit(text, target):
    if target.get('eid'):
        art = article_by_eid(text, target['eid'])
        return sub(art, target['path']) if art else None
    parts = [sub(a, target['path']) for a in articles(text, target['articles'])]
    return next((p for p in parts if printed(p)), parts[0] if parts else None)


def parse_target(row):
    d = row['detail']
    m = re.search(r"Inline footnote cites SR ([\d.]+)", d)
    if m:
        return {'sr': m.group(1), 'level': 'act', 'articles': [], 'path': ''}
    m = re.search(r"subdivision '([^']+)' (?:does not exist in|in) SR ([\d.]+) Art\. ([0-9a-z]+)", d)
    if m:
        return {'sr': m.group(2), 'level': 'unit', 'articles': [m.group(3).lower()], 'path': m.group(1)}
    m = re.search(r"-> SR ([\d.]+) Art\. (\d+[a-z]*)(?:\s*(-|und)\s*(\d+[a-z]*))?,", d)
    if m:
        a, b = m.group(2).lower(), (m.group(4) or '').lower()
        arts = [a] + ([b] if b else [])
        if m.group(3) == '-' and a.isdigit() and b.isdigit():
            arts = [str(i) for i in range(int(a), int(b) + 1)]
        return {'sr': m.group(1), 'level': 'unit', 'articles': arts, 'path': ''}
    return None


def parse_source(row):
    m = re.search(r'Art\. [0-9a-z]+(?: Abs\. (\S+))?$', row['site'])
    return {'sr': row['sr'], 'eid': row['art_eid'], 'path': (m.group(1) if m and m.group(1) else '')}


def text_at(vs, i, calls):
    return doc(vs[i][2], calls)['text']


def first_of_run(vs, hi, same, calls):
    """The lowest index lo <= hi such that same(text) holds for lo..hi, by binary search."""
    lo, top = 0, hi
    while lo < top:
        mid = (lo + top) // 2
        if same(text_at(vs, mid, calls)):
            top = mid
        else:
            lo = mid + 1
    return lo


def end_from_note(text, tgt, after, upto):
    """The latest date in (after, upto] that a note on the target, or on the nearest unit above it, gives for a repeal or a new wording."""
    steps = tgt['path'].split('/') if tgt['path'] else []
    for k in range(len(steps), -1, -1):
        part = unit(text, {**tgt, 'path': '/'.join(steps[:k])})
        if part is None:
            continue
        cut = HEAD_END.search(part, 1)
        found = [german_date(d) for n in notes(part[:cut.start()] if cut else part)
                 for d in re.findall(r'(?:Aufgehoben|Fassung gemäss)\b.*?(?:mit Wirkung|in Kraft) (?:seit|vom) (\d{1,2}\. \S+ \d{4})', n)]
        found = [d for d in found if d and after < d <= upto]
        return max(found) if found else ''
    return ''


def caveat(out, c):
    return '; '.join(x for x in (out.get('caveat'), c) if x)


def decide(row, calls):
    src, tgt = parse_source(row), parse_target(row)
    if not tgt:
        return {'result': 'undetermined', 'case': 'target_not_parsed', 'explanation': 'The fault names no target this run can read.'}
    out = {'target_sr': tgt['sr'], 'target_articles': ' '.join(tgt['articles']), 'target_path': tgt['path'], 'target_level': tgt['level'],
           'source_path': src['path']}
    q, sacts = acts(src['sr'])
    calls.append(q)
    live = [a for a, _, e in sacts if not e or e > D]
    if not live:
        return {**out, 'result': 'undetermined', 'case': 'source_act_unread', 'explanation': f'Fedlex files no act in force under SR {src["sr"]}.'}
    iD = None
    for s_act in live:
        q, svs = versions(s_act)
        calls.append(q)
        iD = on(svs, D)
        if iD is not None:
            break
    if iD is None:
        return {**out, 'result': 'undetermined', 'case': 'source_act_unread', 'explanation': f'No version of SR {src["sr"]} applies on D.'}
    t = doc(svs[iD][2], calls)
    out['source_fingerprint'] = t.get('sha256', '')
    out['source_version_on_d'] = svs[iD][0]
    words = unit(t['text'], src)
    if not printed(words):
        return {**out, 'result': 'undetermined', 'case': 'source_not_found', 'explanation': f'The version of SR {src["sr"]} on D prints no {src["eid"]} {src["path"]}.'}
    want = plain(words)
    i = first_of_run(svs, iD, lambda x: plain(unit(x, src) or '') == want, calls)
    S = svs[i][0]
    out['source_in_force_from'] = S
    entry = next((e for a, e, _ in sacts if a == s_act), '')
    if i == 0 and entry and entry < S:
        out['source_entered_into_force'] = entry
        m = re.search(r'<article\b[^>]*\beId="%s"[^>]*>' % re.escape(src['eid']), t['text'])
        art, steps = element(t['text'], m.start()), src['path'].split('/') if src['path'] else []
        outer = [sub(art, '/'.join(steps[:k])) or '' for k in range(1, len(steps))]
        own = head_notes(t['text'], m.start(), containers=False) + [n for o in outer for n in notes(o[:HEAD_END.search(o, 1).start()] if HEAD_END.search(o, 1) else o)]
        amending = [n for n in own + notes(words) if re.search(r'Fassung gemäss|Eingefügt durch|Berichtigt', n)]
        dates = [german_date(m) for n in amending for m in re.findall(r'in Kraft seit (\d{1,2}\. \S+ \d{4})', n)]
        earliest = min([german_date(d) for n in notes(art) for d in re.findall(r'(?:in Kraft|mit Wirkung) seit (\d{1,2}\. \S+ \d{4})', n)] or ['9999'])
        above = [german_date(d) for n in head_notes(t['text'], m.start(), article=False) if re.search(r'Eingefügt durch|Fassung gemäss', n)
                 for d in re.findall(r'in Kraft seit (\d{1,2}\. \S+ \d{4})', n)]
        above = [d for d in above if d and d <= earliest]
        undated_above = [n for n in head_notes(t['text'], m.start(), article=False)
                         if re.search(r'Eingefügt durch|Fassung gemäss', n) and not re.search(r'in Kraft seit', n)]
        if not amending and undated_above:
            out.pop('source_in_force_from')
            return {**out, 'result': 'undetermined', 'case': 'source_before_coverage',
                    'explanation': f'The source unit has its words in the first version Fedlex holds ({S}), and a note on a heading above it inserts or amends it without a date.'}
        if not amending and above and max(above) <= S:
            S = out['source_in_force_from'] = max(above)
            out['caveat'] = 's_from_container_note'
        elif not amending:
            S = out['source_in_force_from'] = entry
            out['caveat'] = 's_from_notes'
        elif len(dates) >= len(amending) and all(dates) and max(dates) <= S:
            S = out['source_in_force_from'] = max(dates)
            out['caveat'] = 's_from_notes'
        else:
            out.pop('source_in_force_from')
            return {**out, 'result': 'undetermined', 'case': 'source_before_coverage',
                    'explanation': f'The source unit has its words in the first version Fedlex holds ({S}), the act entered into force on {entry}, '
                                   'and a note that amends the unit states no date.'}
        later = [d for o in outer for n in last_note(o) if n not in words and re.search(r'Eingefügt durch|Fassung gemäss', notes(n)[0])
                 for d in [german_date(x) for x in re.findall(r'in Kraft seit (\d{1,2}\. \S+ \d{4})', notes(n)[0])] if d and d > S]
        if later:
            out.pop('source_in_force_from')
            out.pop('caveat', None)
            return {**out, 'result': 'undetermined', 'case': 'source_before_coverage',
                    'explanation': f'The source unit has its words in the first version Fedlex holds ({svs[i][0]}). A note at the end of a unit that holds it '
                                   f'inserts or amends text from {max(later)}, and its place does not show whether that text is the source unit.'}
    q, tacts = acts(tgt['sr'])
    calls.append(q)
    if not tacts:
        return {**out, 'result': 'dangling', 'case': 'no_act_under_sr', 'explanation': f'Fedlex files no act under SR {tgt["sr"]}.'}
    if tgt['level'] == 'act':
        # Where a link has fedlex:rs-uri, that names the act and href a taxonomy entry.
        refs = re.findall(r'(<ref\b[^>]*>)\s*SR\s*<b>%s</b>' % re.escape(tgt['sr']), words)
        links = [re.search(r'\sfedlex:rs-uri="([^"]+)"', r) or re.search(r'\shref="([^"]+)"', r) for r in refs]
        linked = [a for a in (m.group(1) for m in links if m) if any(x == a and en and en <= S for x, en, _ in tacts)]
        t_act = linked[0] if linked else next((a for a, en, e in tacts if en and en <= S and (not e or e > S)), tacts[-1][0])
        out['target_act_from'] = 'footnote_link' if linked else 'sr_number'
        ends = [e for a, _, e in tacts if a == t_act and e]
        out['target_act'] = t_act
        if not ends:
            return {**out, 'result': 'resolved', 'case': 'act_in_force_on_d', 'explanation': f'Fedlex states no end for {t_act}.'}
        end = ends[0]
        entry = next(en for a, en, _ in tacts if a == t_act)
        out['target_ended_on'] = end
        if entry and entry > S:
            return {**out, 'result': 'dangling', 'case': 'act_entered_into_force_after_source', 'explanation': f'{t_act} entered into force on {entry}, after S ({S}).'}
        case = 'ended_after_source' if end > S else 'ended_on_source_date' if end == S else 'ended_before_source'
        if t_act in _end_from_applicability:
            return {**out, 'result': 'resolved_at_other_date', 'case': case, 'caveat': caveat(out, 'act_end_from_applicability'),
                    'explanation': f'Fedlex states no date {t_act} is no longer in force, and the end of its applicability as the day before {end}; S is {S}.'}
        return {**out, 'result': 'resolved_at_other_date', 'case': case, 'basis_note': 'act-level',
                'explanation': f'Fedlex states {t_act} no longer in force from {end}; S is {S}.'}
    best = None
    for a, en, e in tacts:
        q, tvs = versions(a)
        calls.append(q)
        if tvs and (best is None or on(tvs, S) is not None or on(tvs, D) is not None):
            best = (a, tvs)
            if on(tvs, S) is not None:
                break
    t_act, tvs = best
    out['target_act'] = t_act
    checked = {}

    def through(i):
        if i == len(tvs) - 1 and tvs[i][1] and tvs[i][1] < D and p(i):
            out['target_last_printed'] = tvs[i][0]
            return (datetime.date.fromisoformat(tvs[i][1]) + datetime.timedelta(days=1)).isoformat()
        return ''

    def p(idx):
        if idx not in checked:
            checked[idx] = printed(unit(text_at(tvs, idx, calls), tgt))
        return checked[idx]

    def refine(idx):
        if idx == 0:
            return tvs[0][0]
        out['target_last_printed'] = tvs[idx - 1][0]
        d = end_from_note(text_at(tvs, idx, calls), tgt, tvs[idx - 1][0], tvs[idx][0])
        if d and d != tvs[idx][0]:
            out['caveat'] = caveat(out, 'end_from_note')
        return d or tvs[idx][0]

    def case_of(end):
        return 'ended_after_source' if end > S else 'ended_on_source_date' if end == S else 'ended_before_source'

    jS, jD = on(tvs, S), on(tvs, D)
    out['target_first_version'] = tvs[0][0]
    if jD is not None and p(jD):
        out['target_checked'] = ' '.join(tvs[k][0] for k in sorted(checked))
        return {**out, 'result': 'resolved', 'case': 'printed_on_d', 'explanation': 'Fedlex prints the target on D.'}
    entry = next((en for a, en, _ in tacts if a == t_act), '')
    if entry and entry > S:
        cover = next((a for a, en, e in tacts if en and en <= S and (not e or e > S)), None)
        if cover is None:
            out['target_checked'] = ' '.join(tvs[k][0] for k in sorted(checked))
            return {**out, 'result': 'undetermined', 'case': 'target_act_entered_after_source',
                    'explanation': f'No act Fedlex files under SR {tgt["sr"]} was in force on S ({S}); {t_act} entered into force on {entry}.'}
        q, cvs = versions(cover)
        calls.append(q)
        if not cvs:
            for k in ('target_first_version', 'target_checked'):
                out.pop(k, None)
            return {**out, 'target_act': cover, 'result': 'undetermined', 'case': 'target_act_unread',
                    'explanation': f'The act in force under SR {tgt["sr"]} on S ({S}) is {cover}, and Fedlex holds no German XML version of it.'}
        t_act, tvs = cover, cvs
        out['target_act'] = t_act
        checked.clear()
        jS, jD = on(tvs, S), on(tvs, D)
        out['target_first_version'] = tvs[0][0]
    if jS is not None and p(jS):
        top = jD if jD is not None else len(tvs) - 1
        lo, hi = min(jS + 1, top), top
        while lo < hi:
            mid = (lo + hi) // 2
            if p(mid):
                lo = mid + 1
            else:
                hi = mid
        end = through(lo) or refine(lo)
        out.update(target_ended_on=end, target_checked=' '.join(tvs[k][0] for k in sorted(checked)))
        return {**out, 'result': 'resolved_at_other_date', 'case': case_of(end),
                'explanation': f'The target is printed on S ({S}) and not from {end}.'}
    upto = jS if jS is not None else max(i for i, v in enumerate(tvs) if v[0] <= S) if any(v[0] <= S for v in tvs) else -1
    if upto >= 0 and p(0):
        lo, hi = 0, upto
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if p(mid):
                lo = mid
            else:
                hi = mid - 1
        end = refine(lo + 1) if lo + 1 < len(tvs) else through(lo)
        out.update(target_ended_on=end, target_checked=' '.join(tvs[k][0] for k in sorted(checked)))
        return {**out, 'result': 'resolved_at_other_date', 'case': case_of(end), 'explanation': f'The target was last printed before {end}; S is {S}.'}
    if upto < 0 and p(0):
        first = text_at(tvs, 0, calls)
        heads = [n for a in articles(first, tgt['articles']) for n in head_notes(first, first.find(a), containers=False)]
        u = unit(first, tgt) or '' if tgt['path'] else ''
        cut = HEAD_END.search(u, 1)
        added = [german_date(m) for n in heads + notes(u[:cut.start()] if cut else u) if 'Eingefügt durch' in n
                 for m in re.findall(r'in Kraft seit (\d{1,2}\. \S+ \d{4})', n)]
        if any(a and a > S for a in added):
            out['target_checked'] = ' '.join(tvs[k][0] for k in sorted(checked))
            return {**out, 'result': 'dangling', 'case': 'target_inserted_after_source', 'caveat': caveat(out, 'target_dates_from_notes'),
                    'explanation': f'A note on the target says it was inserted from {max(added)}, after S ({S}).'}
        top = jD if jD is not None else len(tvs) - 1
        lo, hi = 0, top
        while lo < hi:
            mid = (lo + hi) // 2
            if p(mid):
                lo = mid + 1
            else:
                hi = mid
        end = through(lo) or refine(lo)
        out.update(target_ended_on=end, target_checked=' '.join(tvs[k][0] for k in sorted(checked)))
        return {**out, 'result': 'resolved_at_other_date', 'case': case_of(end), 'caveat': caveat(out, 'target_dates_from_notes'),
                'explanation': f'S ({S}) is before the first version Fedlex holds of the target act ({tvs[0][0]}); the target is printed there, '
                               f'no note says it was inserted after S, and it is not printed from {end}.'}
    out['target_checked'] = ' '.join(tvs[k][0] for k in sorted(checked))
    at = max(upto, 0)
    first = text_at(tvs, at, calls)
    steps = tgt['path'].split('/') if tgt['path'] else []
    for k in range(len(steps), -1, -1):
        part = unit(first, {**tgt, 'path': '/'.join(steps[:k])})
        if part is None or printed(part):
            if part is not None:
                break
            continue
        own = re.sub(r'<(paragraph|item|point|subparagraph|level)\b.*', '', part[1:], flags=re.S)
        gone = [german_date(m) for n in notes(own) for m in re.findall(r'Aufgehoben\b.*?(?:mit Wirkung|in Kraft) seit (\d{1,2}\. \S+ \d{4})', n)]
        if gone and all(gone):
            end = max(gone)
            out['target_ended_on'] = end
            case = 'ended_after_source' if end > S else 'ended_on_source_date' if end == S else 'ended_before_source'
            return {**out, 'result': 'resolved_at_other_date', 'case': case, 'caveat': caveat(out, 'target_dates_from_notes'),
                    'explanation': f'The target is not printed in the version of {tvs[at][0]}; a note there says it was repealed from {end}. S is {S}.'}
        break
    if upto < 0:
        return {**out, 'result': 'undetermined', 'case': 'target_before_coverage',
                'explanation': f'Fedlex holds no version of the target act on S ({S}); its first is {tvs[0][0]}, and the versions read ({out["target_checked"]}) don\'t print the target.'}
    return {**out, 'result': 'dangling', 'case': 'not_printed', 'caveat': caveat(out, 'checked_dates_only'),
            'explanation': f'The target is printed in none of the versions read ({out["target_checked"]}).'}


def main(pilot):
    global D
    D = PILOT_D if pilot else FULL_D
    src = os.path.join(F.WORK, 'sources', 'lean-ch-law' if pilot else 'lean-ch-law-' + FULL_COMMIT[:8])
    faults = [x for x in csv.DictReader(open(os.path.join(src, 'results', 'faults.csv'), encoding='utf-8')) if x['family'] == 'reference']
    picks = sorted(random.Random(SEED).sample(range(len(faults)), N)) if pilot else range(len(faults))
    width = 2 if pilot else 3
    rows = [{'id': f'ch-lcl-{(i if pilot else k) + 1:0{width}d}', 'their_row': k + 1,
             **{c: faults[k][c] for c in ('kind', 'review', 'significance', 'sr', 'dst_sr', 'art_eid', 'site', 'fedlex_url', 'detail', 'review_note')}}
            for i, k in enumerate(picks)]
    out_dir = os.path.join(HERE, 'pilot' if pilot else 'results')
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'sample.csv') if pilot else os.path.join(HERE, 'input.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    ids = set() if pilot else {x['id'] for x in csv.DictReader(
        open(os.path.join(F.WORK, 'sources', 'lean-ch-law-' + IDS_COMMIT[:8], 'results', 'faults.csv'), encoding='utf-8'))}
    out = []
    for row in rows:
        calls = []
        res = decide(row, calls)
        theirs = hashlib.sha256('\x1f'.join(('reference', row['kind'], row['sr'], row['site'], row['detail'])).encode('utf-8')).hexdigest()[:12]
        out.append({**row, **({} if pilot else {'their_id': theirs if theirs in ids else ''}), 'D': D, 'K': K, **res, 'basis': 'mechanical', 'language': 'de',
                    'caveats': 'windows_as_stated_now; not_authentic; publisher_hash_absent' + ('; ' + res['caveat'] if res.get('caveat') else ''),
                    'calls': sorted(set(calls))})
        print(row['id'], res['result'], res.get('case', ''), F.stats, flush=True)
    cols = ['id', 'their_row'] + ([] if pilot else ['their_id']) + ['kind', 'review', 'sr', 'site', 'detail', 'D', 'K', 'result', 'case', 'source_in_force_from',
            'source_entered_into_force', 'target_sr', 'target_act', 'target_act_from', 'target_level', 'target_articles', 'target_path', 'target_last_printed', 'target_ended_on',
            'target_first_version', 'target_checked', 'source_version_on_d', 'source_fingerprint', 'basis', 'language', 'caveats',
            'fedlex_url', 'explanation']
    with open(os.path.join(out_dir, 'results.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        w.writerows(out)
    with open(os.path.join(out_dir, 'rows.jsonl'), 'w', encoding='utf-8') as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n')
    count, by_result = {}, {}
    for x in out:
        k = x['result'] + (f" / {x['case']}" if x.get('case') else '')
        count[k] = count.get(k, 0) + 1
        by_result[x['result']] = by_result.get(x['result'], 0) + 1
    head = {'rows': len(out), 'drawn_from': len(faults), 'seed': SEED} if pilot else {'rows': len(out), 'source_commit': FULL_COMMIT}
    by_verdict = {}
    for x in out:
        k = x['result'] + (f" / {x['case']}" if x.get('case') else '')
        by_verdict.setdefault(x['review'], {}).setdefault(k, 0)
        by_verdict[x['review']][k] += 1
    extra = {} if pilot else {'by_their_verdict': {v: dict(sorted(c.items())) for v, c in sorted(by_verdict.items())}}
    with open(os.path.join(out_dir, 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump({**head, 'D': D, 'K': K, 'annex': None, 'results': dict(sorted(by_result.items())),
                   'results_by_case': dict(sorted(count.items())), **extra,
                   'review': 'Not reviewed. A trial run under no annex.'}, f, ensure_ascii=False, indent=1)
        f.write('\n')
    print(json.dumps(count), F.stats)


if __name__ == '__main__':
    if sys.argv[1:] not in ([], ['--pilot']):
        sys.exit('run.py [--pilot]')
    main(sys.argv[1:] == ['--pilot'])
