"""Paced, disk-cached client for the Bron API. Every answer is kept under work/cache/bron/."""
import hashlib
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = 'https://bron.steddle.com/api/v1'
UA = 'steddle-lean-law-poc (recheck; contact via steddle.com)'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
WORK = os.environ.get('RECHECK_WORK') or os.path.join(ROOT, 'work')
CACHE = os.path.join(WORK, 'cache', 'bron')
MIN_GAP = 0.55
_last = [0.0]
stats = {'fetched': 0, 'cached': 0}


def _key(path, params):
    q = urllib.parse.urlencode(sorted((k, v) for k, v in (params or {}).items() if v is not None))
    url = BASE + path + ('?' + q if q else '')
    return url, os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest()[:40] + '.json')


def get(path, params=None):
    """Return {'status': int, 'body': dict|None, 'url': str}. 4xx answers are cached too: a not-found is an answer."""
    url, fn = _key(path, params)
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
        req = urllib.request.Request(url, headers={'User-Agent': UA, 'Accept': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                status, raw = r.status, r.read()
        except urllib.error.HTTPError as e:
            status, raw = e.code, e.read()
            if status in (429, 503):
                retry = int(e.headers.get('Retry-After') or 30)
                time.sleep(min(max(retry, 5), 300))
                continue
        except (urllib.error.URLError, TimeoutError) as e:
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
