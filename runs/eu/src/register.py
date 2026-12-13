"""Paced, disk-cached GET client for the EU's own register (Cellar SPARQL and content negotiation).

Every answer is kept under work/cache/eu/register/ with its URL and fetch time. REGISTER_OFFLINE=1 forbids any request.
"""
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

ENDPOINT = 'https://publications.europa.eu/webapi/rdf/sparql'
UA = 'steddle-lean-law-poc (recheck-eu; contact via steddle.com)'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
WORK = os.environ.get('RECHECK_WORK') or os.path.join(ROOT, 'work')
CACHE = os.path.join(WORK, 'cache', 'eu', 'register')
MIN_GAP = 0.55
PREFIX = 'PREFIX cdm: <http://publications.europa.eu/ontology/cdm#>\nPREFIX xsd: <http://www.w3.org/2001/XMLSchema#>\n'
_last = [0.0]
stats = {'fetched': 0, 'cached': 0}


def get(url, accept, lang=None):
    """{'status', 'url', 'fetched_at', 'text'}."""
    fn = os.path.join(CACHE, hashlib.sha256(f'{url}|{accept}|{lang}'.encode()).hexdigest()[:40] + '.json')
    if os.path.exists(fn):
        stats['cached'] += 1
        with open(fn) as f:
            return json.load(f)
    if os.environ.get('REGISTER_OFFLINE'):
        raise RuntimeError(f'REGISTER_OFFLINE: {url} is not in the cache')
    os.makedirs(CACHE, exist_ok=True)
    headers = {'User-Agent': UA, 'Accept': accept}
    if lang:
        headers['Accept-Language'] = lang
    for attempt in range(4):
        wait = _last[0] + MIN_GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers, method='GET'), timeout=120) as r:
                status, raw, final = r.status, r.read(), r.geturl()
        except urllib.error.HTTPError as e:
            status, raw, final = e.code, e.read(), url
            if status in (429, 503):
                time.sleep(30)
                continue
        except (urllib.error.URLError, TimeoutError):
            time.sleep(10 * (attempt + 1))
            continue
        out = {'status': status, 'url': url, 'final_url': final, 'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
               'text': raw.decode('utf-8', 'replace')}
        stats['fetched'] += 1
        if status < 500:
            with open(fn, 'w') as f:
                json.dump(out, f)
        return out
    return {'status': 0, 'url': url, 'text': ''}


def sparql(query):
    url = ENDPOINT + '?' + urllib.parse.urlencode({'query': PREFIX + query, 'format': 'application/sparql-results+json'})
    r = get(url, 'application/sparql-results+json')
    if r['status'] != 200:
        return r, []
    return r, [{k: v['value'] for k, v in b.items()} for b in json.loads(r['text'])['results']['bindings']]
