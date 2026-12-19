"""A paced GET reader with a disk cache under work/cache/ca-on/.

Each answer is kept with its URL, the UTC time of the fetch and its sha256. CAON_OFFLINE=1 forbids any request.
One request every 2 seconds per host, counted from the log on disk so a new process keeps the pace. No redirect is
followed, nothing is retried, and the first answer that is not 200 stops the run and every later request to that
host. A 404 for /robots.txt means the host has none, and stops nothing.

    python3 -I -B runs/ca-on/src/fetch.py <url>    prints the cached body's path, fetching it once
    python3 -I -B runs/ca-on/src/fetch.py --fill   fetches what the cache lacks of reads.csv, and compares every body
"""
import csv, hashlib, json, os, sys, time, urllib.error, urllib.parse, urllib.request

L = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
CACHE = os.path.join(L, 'work', 'cache', 'ca-on')
LOG = os.path.join(CACHE, 'requests.jsonl')
LIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'reads.csv')
FILL = 'python3 -I -B runs/ca-on/src/fetch.py --fill'
UA = 'steddle-lean-law-poc'
PACE = 2.0
HOSTS = {'www.ontario.ca', 'www.toronto.ca', 'raw.githubusercontent.com', 'api.github.com'}


class Stop(RuntimeError):
    pass


class _NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


_open = urllib.request.build_opener(_NoRedirect).open


def path(url):
    return os.path.join(CACHE, urllib.parse.urlsplit(url).hostname, hashlib.sha256(url.encode()).hexdigest()[:24])


def meta(url):
    return json.load(open(path(url) + '.json'))


def get(url, accept='*/*'):
    p = path(url)
    if os.path.exists(p + '.json'):
        return open(p + '.body', 'rb').read()
    if os.environ.get('CAON_OFFLINE'):
        raise Stop(f'CAON_OFFLINE: {url} is not in the cache')
    host = urllib.parse.urlsplit(url).hostname
    if not url.startswith('https://') or host not in HOSTS:
        raise Stop(f'not an allowed host: {url}')
    os.makedirs(os.path.dirname(p), exist_ok=True)
    last = 0.0
    if os.path.exists(LOG):
        for line in open(LOG):
            x = json.loads(line)
            if urllib.parse.urlsplit(x['url']).hostname == host:
                last = max(last, x['t'])
                if x['code'] != 200 and not (x['code'] == 404 and x['url'].endswith('/robots.txt')):
                    raise Stop(f'{host} answered {x["code"]} for {x["url"]} at {x["at"]}: no more requests there')
    wait = last + PACE - time.time()
    if wait > 0:
        time.sleep(wait)
    when = time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime())
    code, body, err, headers = None, b'', '', {}
    try:
        r = _open(urllib.request.Request(url, headers={'Accept': accept, 'User-Agent': UA}), timeout=120)
        code, body, headers = r.status, r.read(), dict(r.headers)
    except urllib.error.HTTPError as e:
        code, err, headers = e.code, str(e), dict(e.headers or {})
    except Exception as e:
        err = repr(e)
    t = time.time()
    with open(LOG, 'a') as f:
        f.write(json.dumps({'url': url, 'at': when, 'code': code, 'bytes': len(body), 't': t}) + '\n')
    if code != 200 or err:
        raise Stop(f'{url}: HTTP {code}, {err}; no retry')
    open(p + '.body', 'wb').write(body)
    json.dump({'url': url, 'fetched_utc': when, 'status': code, 'sha256': hashlib.sha256(body).hexdigest(),
               'bytes': len(body), 'headers': {k: v for k, v in headers.items() if k.lower() != 'set-cookie'}},
              open(p + '.json', 'w'), indent=1)
    return body


def listed():
    return list(csv.DictReader(open(LIST, encoding='utf-8')))


def missing():
    return [r['url'] for r in listed() if not os.path.exists(path(r['url']) + '.json')]


def versions_read(url, body):
    """What run.py reads from a version list. The rest of the answer, such as the search's 'took', changes per request."""
    lang = url.split('/legislation/')[1].split('/')[0]
    try:
        d = json.loads(body)
        v = d['aggregations']['all']['versions']
        return {'failed': d['_shards']['failed'], 'doc_count': v['doc_count'], 'versions': sorted(
            [s['alias'][lang], s['dateFrom'][lang], s['dateTo'][lang] if s.get('dateTo') else None]
            for s in (h['_source'] for h in v['hits']['hits']['hits']))}
    except (ValueError, KeyError, TypeError):
        return None


def versions_diff(old, new):
    if new is None:
        return 'not a version list'
    o, n = {v[0]: v for v in old['versions']}, {v[0]: v for v in new['versions']}
    parts = [f'{k} {old[k]} now {new[k]}' for k in ('failed', 'doc_count') if old[k] != new[k]]
    parts += [f'added {a}' for a in sorted(n.keys() - o.keys())] + [f'removed {a}' for a in sorted(o.keys() - n.keys())]
    parts += [f'changed {a} {o[a][1:]} now {n[a][1:]}' for a in sorted(o.keys() & n.keys()) if o[a] != n[a]]
    return '; '.join(parts)


def fill():
    rows, differ = listed(), 0
    for i, r in enumerate(rows, 1):
        had = os.path.exists(path(r['url']) + '.json')
        try:
            body = get(r['url'])
        except Stop as e:
            sys.exit(f'stopped at {i} of {len(rows)}: {e}')
        now, how = hashlib.sha256(body).hexdigest(), f'{i}/{len(rows)} {"cached " if had else "fetched"}'
        if r['compare'] == 'versions':
            old, new = json.loads(r['versions']), versions_read(r['url'], body)
            if new == old:
                print(f'{how} same    {r["url"]} (versions{"" if now == r["sha256"] else "; bytes differ"})')
                continue
            print(f'{how} DIFFERS {r["url"]} versions: {versions_diff(old, new)}; bytes list {r["sha256"]} now {now}')
        elif now == r['sha256']:
            print(f'{how} same    {r["url"]}')
            continue
        else:
            print(f'{how} DIFFERS {r["url"]} list {r["sha256"]} now {now}')
        differ += 1
    print(f'{len(rows)} of {len(rows)} addresses in the cache: {len(rows) - differ} match reads.csv, {differ} differ')
    return 1 if differ else 0


if __name__ == '__main__':
    if sys.argv[1] == '--fill':
        sys.exit(fill())
    get(sys.argv[1], *sys.argv[2:3])
    print(path(sys.argv[1]) + '.body')
