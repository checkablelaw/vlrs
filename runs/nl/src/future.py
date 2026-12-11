"""Future texts that wetten.overheid.nl shows and that neither the publisher's repository nor Bron holds.

The site announces them on the current text as 'Toekomstige wijziging(en) voorzien met ingang van: <date>' and serves each at /<rid>/<date>/0. They have no bytes in the repository, so this reads the site's HTML: a mechanical match of the unit's link, never a citation.
"""
import os
import re
import time
import urllib.request

import bron

SITE = 'https://wetten.overheid.nl'
CACHE = os.path.join(bron.WORK, 'cache', 'pub-site')
_last = [0.0]
PATH_KIND = {'artikel': 'Artikel', 'bijlage': 'Bijlage', 'hoofdstuk': 'Hoofdstuk', 'titeldeel': 'Titeldeel', 'afdeling': 'Afdeling',
             'paragraaf': 'Paragraaf', 'deel': 'Deel', 'boek': 'Boek', 'titel': 'Titel'}


def _page(path):
    fn = os.path.join(CACHE, path.strip('/').replace('/', '_') + '.html')
    if os.path.exists(fn):
        return open(fn, encoding='utf-8', errors='replace').read()
    if os.environ.get('BRON_OFFLINE'):
        return None
    os.makedirs(CACHE, exist_ok=True)
    wait = _last[0] + 1.0 - time.time()
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    try:
        with urllib.request.urlopen(urllib.request.Request(SITE + path, headers={'User-Agent': bron.UA}), timeout=180) as r:
            s = r.read().decode('utf-8', 'replace')
    except urllib.error.HTTPError as e:
        s = f'<!-- http {e.code} -->'
    with open(fn, 'w', encoding='utf-8') as f:
        f.write(s)
    with open(fn + '.meta', 'w') as m:
        m.write(f'{SITE + path} {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}\n')
    return s


def _iso(dmy):
    d, m, y = dmy.split('-')
    return f'{y}-{m}-{d}'


_dates = {}


def future_dates(rid):
    if rid not in _dates:
        s = _page(f'/{rid}') or ''
        _dates[rid] = sorted({_iso(d) for d in re.findall(r'Toekomstige wijziging\(en\) voorzien met ingang van: (\d\d-\d\d-\d{4})', s)})
    return _dates[rid]


def prints(rid, kind, num):
    """The first future text on the site that prints the artikel with text, not as '[Vervallen per ...]', with the day it is to come into force; or None."""
    if kind != 'artikel':
        return None
    for day in future_dates(rid):
        s = _page(f'/{rid}/{day}/0') or ''
        m = re.search(rf'<div class="artikel" id="(?:[^"]*_)?Artikel{re.escape(num)}">', s)
        if not m:
            continue
        nxt = s.find('<div class="artikel" id="', m.end())
        block = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', s[m.end():nxt if nxt > 0 else len(s)]))
        if '[Vervallen per' in block:
            continue
        return {'from': day, 'url': f'{SITE}/{rid}/{day}/0', 'retrieved': open(os.path.join(CACHE, f'{rid}_{day}_0.html.meta')).read().split()[1][:10]}
    return None
