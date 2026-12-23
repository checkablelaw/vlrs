"""Checks a run's run.json against the folder it describes.

python3 -I -B .github/run_manifest.py runs/<code>

Exit 0 when every file of the folder but run.json is listed with its sha256, nothing else is listed, and the manifest says
what can't be replayed. A hash or a day the folder doesn't hold is written null, never guessed.
"""
import hashlib
import json
import os
import re
import sys

DAY = re.compile(r'^[0-9]{4}-[0-9]{2}-[0-9]{2}$')
SHA = re.compile(r'^sha256:[0-9a-f]{64}$')
COMMIT = re.compile(r'^[0-9a-f]{40}$')
KEYS = {'id', 'folder', 'as_of', 'as_known_on', 'dates_stated_in', 'standard', 'upstream', 'licence', 'report', 'replay', 'files'}

folder = sys.argv[1].rstrip('/')
problems = []


def need(ok, why):
    if not ok:
        problems.append(why)


m = json.load(open(os.path.join(folder, 'run.json'), encoding='utf-8'))
need(set(m) == KEYS, f'keys {sorted(set(m) ^ KEYS)} are missing or unknown')
code = os.path.basename(folder)
need(m.get('folder') == f'runs/{code}', f"folder is {m.get('folder')!r}, not runs/{code}")
need(isinstance(m.get('as_of'), str) and DAY.match(m['as_of']), 'as_of is no day')
need(m.get('id') == f"{code}-{m.get('as_of')}", f"id is {m.get('id')!r}, not {code}-<as_of>")
need(isinstance(m.get('as_known_on'), list) and all(DAY.match(d) for d in m['as_known_on']), 'as_known_on is no list of days')
need(os.path.isfile(os.path.join(folder, str(m.get('dates_stated_in')))), 'dates_stated_in names no file of the folder')
for key in ('licence', 'report'):
    need(os.path.isfile(os.path.join(folder, str(m.get(key)))), f'{key} names no file of the folder')
for u in m.get('upstream') or [None]:
    need(isinstance(u, dict) and u.get('repository', '').startswith('https://github.com/') and COMMIT.match(u.get('commit') or '')
         and os.path.isfile(os.path.join(folder, str(u.get('stated_in')))), f'upstream {u!r} needs a GitHub repository, a full commit and the file that states it')

replay = m.get('replay') or {}
need(set(replay) == {'summary', 'full', 'readings'}, 'replay needs summary, full and readings')
s = replay.get('summary')
need(s is None or (isinstance(s.get('command'), str) and isinstance(s.get('writes'), list) and s['writes']
                   and all(w in (m.get('files') or {}) for w in s['writes'])), 'summary names no command or writes files the folder lacks')
full = replay.get('full') or {}
need(full.get('possible') is False, 'full.possible is not false: no run replays in full from this repository')
missing = full.get('missing')
need(isinstance(missing, list) and missing, 'full.missing lists nothing')
for x in missing or []:
    need(isinstance(x, dict) and bool(x.get('what')) and (x.get('sha256') is None or bool(SHA.match(str(x.get('sha256'))))),
         f'missing {x!r} needs what, and a sha256 that is null or stated')
need(isinstance(replay.get('readings'), list), 'readings is no list')
for r in replay.get('readings') or []:
    need(os.path.isfile(os.path.join(folder, r)), f'reading {r} is no file of the folder')

listed = m.get('files') or {}
on_disk = {}
for root, dirs, names in os.walk(folder):
    dirs[:] = [d for d in dirs if d != '__pycache__']
    for n in names:
        p = os.path.relpath(os.path.join(root, n), folder).replace(os.sep, '/')
        if p != 'run.json':
            on_disk[p] = 'sha256:' + hashlib.sha256(open(os.path.join(root, n), 'rb').read()).hexdigest()
for p in sorted(set(on_disk) - set(listed)):
    problems.append(f'{p} is in the folder and not in run.json')
for p in sorted(set(listed) - set(on_disk)):
    problems.append(f'{p} is in run.json and not in the folder')
for p in sorted(set(listed) & set(on_disk)):
    need(listed[p] == on_disk[p], f'{p} has sha256 {on_disk[p][7:19]}..., run.json says {str(listed[p])[7:19]}...')

for p in problems:
    print(f'FAIL {folder}: {p}')
print(f'{len(on_disk)} files, {len(problems)} failure(s)')
sys.exit(1 if problems else 0)
