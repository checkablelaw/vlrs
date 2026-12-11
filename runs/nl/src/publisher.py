"""Paced, disk-cached reads of the publisher's own BWB repository, for what Bron does not hold: renditions in force after the day Bron last measured."""
import os
import re
import time
import urllib.request

import bron

REPO = 'https://repository.officiele-overheidspublicaties.nl/bwb'
CACHE = os.path.join(bron.WORK, 'cache', 'pub')
_last = [0.0]
stats = {'fetched': 0, 'cached': 0}


def _get(url, fn):
    if os.path.exists(fn):
        stats['cached'] += 1
        return open(fn, 'rb').read()
    if os.environ.get('BRON_OFFLINE'):
        return None
    os.makedirs(CACHE, exist_ok=True)
    wait = _last[0] + bron.MIN_GAP - time.time()
    if wait > 0:
        time.sleep(wait)
    _last[0] = time.time()
    req = urllib.request.Request(url, headers={'User-Agent': bron.UA})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            b = r.read()
    except urllib.error.HTTPError as e:
        b = b'' if e.code == 404 else None
        if b is None:
            return None
    stats['fetched'] += 1
    with open(fn, 'wb') as f:
        f.write(b)
    with open(fn + '.meta', 'w') as m:
        m.write(f'{url} {time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())}\n')
    return b


def manifest(rid):
    """{label: {in_force_from, in_force_until, shown_from, shown_until, file}} from the publisher's manifest, and its retrieval day."""
    b = _get(f'{REPO}/{rid}/manifest.xml', os.path.join(CACHE, f'{rid}_manifest.xml'))
    if not b:
        return None
    s = b.decode('utf-8', 'replace')
    out = {}
    for m in re.finditer(r'<expression label="([^"]+)"><metadata>(.*?)</metadata>(.*?)</expression>', s, re.S):
        label, meta, rest = m.groups()

        def g(k):
            x = re.search(f'<{k}>([^<]*)</{k}>', meta)
            return x[1] if x else None
        until = g('einddatum')
        shown_until = g('zichtdatum_eind')
        out[label] = {'in_force_from': g('datum_inwerkingtreding'),
                      'in_force_until': None if until in (None, '9999-12-31') else until,
                      'shown_from': g('zichtdatum_start'),
                      'shown_until': None if shown_until in (None, '9999-12-31') else shown_until}
    retrieved = open(os.path.join(CACHE, f'{rid}_manifest.xml.meta')).read().split()[1][:10]
    return {'renditions': out, 'retrieved': retrieved}


def document(rid, label):
    return _get(f'{REPO}/{rid}/{label}/xml/{rid}_{label}.xml', os.path.join(CACHE, f'{rid}_{label}.xml'))
