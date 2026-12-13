"""Paced, disk-cached GET client for Fedlex: its SPARQL endpoint and its filestore of consolidations.

Every answer is kept under <work>/cache/ch/register/ with its URL, status, fetch time and the SHA-256 of its bytes.
FEDLEX_OFFLINE=1 forbids any request.
"""
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = 'https://fedlex.data.admin.ch/sparqlendpoint'
UA = 'steddle-lean-law-poc (recheck-ch; contact via steddle.com)'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
WORK = os.environ.get('RECHECK_WORK') or os.path.join(ROOT, 'work')
CACHE = os.path.join(WORK, 'cache', 'ch', 'register')
MIN_GAP = 0.6
PREFIX = ('PREFIX jolux: <http://data.legilux.public.lu/resource/ontology/jolux#>\n'
          'PREFIX skos: <http://www.w3.org/2004/02/skos/core#>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n')
_last = [0.0]
stats = {'fetched': 0, 'cached': 0}


def get(url, accept='*/*'):
    """{'status', 'url', 'fetched_at', 'sha256', 'text'}."""
    fn = os.path.join(CACHE, hashlib.sha256(f'{url}|{accept}'.encode()).hexdigest()[:40] + '.json')
    if os.path.exists(fn):
        stats['cached'] += 1
        with open(fn) as f:
            return json.load(f)
    if os.environ.get('FEDLEX_OFFLINE'):
        raise RuntimeError(f'FEDLEX_OFFLINE: {url} is not in the cache')
    os.makedirs(CACHE, exist_ok=True)
    for attempt in range(4):
        wait = _last[0] + MIN_GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': accept})
            with urllib.request.urlopen(req, timeout=180) as r:
                status, raw = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, raw = e.code, e.read()
            if status in (429, 503):
                time.sleep(30)
                continue
        except (urllib.error.URLError, TimeoutError):
            time.sleep(10 * (attempt + 1))
            continue
        out = {'status': status, 'url': url, 'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               'sha256': 'sha256:' + hashlib.sha256(raw).hexdigest(), 'text': raw.decode('utf-8', 'replace')}
        stats['fetched'] += 1
        if status < 500:
            with open(fn, 'w') as f:
                json.dump(out, f)
        return out
    return {'status': 0, 'url': url, 'text': '', 'sha256': ''}


def sparql(query):
    url = ENDPOINT + '?' + urllib.parse.urlencode({'query': PREFIX + query})
    r = get(url, 'application/sparql-results+json')
    if r['status'] != 200:
        return r, []
    return r, [{k: v['value'] for k, v in b.items()} for b in json.loads(r['text'])['results']['bindings']]
