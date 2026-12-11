"""Paced, disk-cached GET client for legislation.gov.uk.

Every answer is kept under <work>/cache/uk/register/ with its URL, status, fetch time and the SHA-256 of its bytes.
LEGISLATION_OFFLINE=1 forbids any request.
"""
import hashlib
import json
import os
import time
import urllib.error
import urllib.request

BASE = 'https://www.legislation.gov.uk'
UA = 'steddle-lean-law-poc (recheck-uk; contact via steddle.com)'
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
WORK = os.environ.get('RECHECK_WORK') or os.path.join(ROOT, 'work')
CACHE = os.path.join(WORK, 'cache', 'uk', 'register')
MIN_GAP = 0.6
_last = [0.0]
stats = {'fetched': 0, 'cached': 0}


def get(path):
    """{'status', 'url', 'fetched_at', 'sha256', 'text'} for BASE + path."""
    url = BASE + path
    fn = os.path.join(CACHE, hashlib.sha256(url.encode()).hexdigest()[:40] + '.json')
    if os.path.exists(fn):
        stats['cached'] += 1
        with open(fn) as f:
            return json.load(f)
    if os.environ.get('LEGISLATION_OFFLINE'):
        return {'status': 0, 'url': url, 'text': '', 'sha256': ''}
    os.makedirs(CACHE, exist_ok=True)
    for attempt in range(4):
        wait = _last[0] + MIN_GAP - time.time()
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.time()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': UA}), timeout=120) as r:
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
               'sha256': 'sha256:' + hashlib.sha256(raw).hexdigest(), 'text': raw.decode('utf-8', 'replace')}
        stats['fetched'] += 1
        if status < 500:
            with open(fn, 'w') as f:
                json.dump(out, f)
        return out
    return {'status': 0, 'url': url, 'text': '', 'sha256': ''}
