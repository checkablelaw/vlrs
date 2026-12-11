"""Paced, disk-cached GET client for the Bron API. Every answer, 4xx included, is kept under work/cache/eu/bron/."""
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://bron.steddle.com/api/v1'
UA = 'steddle-lean-law-poc (recheck-eu; contact via steddle.com)'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CACHE = os.path.join(os.environ.get('RECHECK_WORK') or os.path.join(ROOT, 'work'), 'cache', 'eu', 'bron')
MIN_GAP = 0.55
_last = [0.0]
stats = {'fetched': 0, 'cached': 0}


def get(path, params=None):
    """{'status', 'url', 'fetched_at', 'body'}. BRON_OFFLINE=1 forbids any request."""
    q = urllib.parse.urlencode(sorted((k, v) for k, v in (params or {}).items() if v is not None))
    url = BASE + path + ('?' + q if q else '')
    fn = os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest()[:40] + '.json')
    if os.path.exists(fn):
        stats['cached'] += 1
        with open(fn) as f:
            return json.load(f)
    if os.environ.get('BRON_OFFLINE'):
        return {'status': 0, 'url': url, 'body': {'error': {'code': 'offline_not_cached'}}}
    os.makedirs(CACHE, exist_ok=True)
    for attempt in range(6):
        wait = _last[0] + MIN_GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'}, method='GET')
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                status, raw = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, raw = e.code, e.read()
            if status in (429, 503):
                time.sleep(min(max(int(e.headers.get('Retry-After') or 30), 5), 300))
                continue
        except (urllib.error.URLError, TimeoutError):
            time.sleep(10 * (attempt + 1))
            continue
        try:
            body = json.loads(raw)
        except ValueError:
            body = {'unparsed': raw[:2000].decode('utf-8', 'replace')}
        out = {'status': status, 'url': url, 'fetched_at': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()), 'body': body}
        stats['fetched'] += 1
        if status < 500:
            with open(fn, 'w') as f:
                json.dump(out, f)
        return out
    return {'status': 0, 'url': url, 'body': None}
