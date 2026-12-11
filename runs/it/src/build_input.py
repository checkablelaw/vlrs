"""Write runs/it/input.csv from dvns-law's risultati/errori.csv at HEAD, and runs/it/input-changes.csv against PILOT_HEAD.

The pilot (60 rows drawn with seed 20261211 from the 681 at PILOT_HEAD, all 'inesistente' and '2027' rows, and the
two named examples) stays fixed: input.csv marks it in `pilot`.
"""
import csv
import io
import os
import random
import re
import subprocess

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
CLONE = os.path.join(ROOT, 'work', 'sources', 'dvns-law')
OUT = os.path.join(ROOT, 'runs', 'it')
HEAD = '9b8405d0da6652b0a49989480425d9c7cbe65e55'
PILOT_HEAD = '5fec1e8de2da9004b7c9f15354a440f1f7b1cca6'
CATS = ('rinvio_a_norma_abrogata', 'rinvio_a_disposizione_inesistente', 'rinvio_che_si_rompera_il_2027')
SEED = 20261211
EXAMPLES = {'E00399', 'E00471'}


def errori(commit):
    raw = subprocess.run(['git', '-C', CLONE, 'show', commit + ':risultati/errori.csv'], check=True,
                         capture_output=True).stdout.decode('utf-8')
    return [x for x in csv.DictReader(io.StringIO(raw))
            if x['blocco'] == 'statale_vigente' and x['categoria'] in CATS]


def urn(link):
    m = re.search(r'\?(urn:nir:[^!]+)', link)
    return m.group(1) if m else ''


def article(u):
    m = re.search(r'~art([0-9a-z]+)$', u)
    return m.group(1) if m else ''


def comma(words):
    m = re.search(r'\bcomma\s+(\d+(?:\s*-\s*[a-z]+)?)', words)
    return re.sub(r'\s', '', m.group(1)) if m else ''


old = errori(PILOT_HEAD)
repealed = sorted(r['id'] for r in old if r['categoria'] == 'rinvio_a_norma_abrogata')
drawn = set(random.Random(SEED).sample(repealed, 60))
pilot = {}
for r in old:
    if r['categoria'] != 'rinvio_a_norma_abrogata':
        pilot[r['id']] = 'all_of_category'
    elif r['id'] in drawn:
        pilot[r['id']] = 'seed_20261211'
    elif r['id'] in EXAMPLES:
        pilot[r['id']] = 'named_example'

new = errori(HEAD)
rows = []
for x in new:
    cu, tu = urn(x['link_citante']), urn(x['link_bersaglio'])
    rows.append({
        'id': x['id'],
        'category': x['categoria'],
        'their_class': x['classe_storica'],
        'grade': x['grado'],
        'pilot': pilot.get(x['id'], ''),
        'citing_act': x['citante'],
        'citing_urn': cu.split('~')[0],
        'citing_article': article(cu),
        'citing_unit': x['dove'],
        'target_urn': tu.split('~')[0],
        'target_article': article(tu),
        'target_comma_in_words': comma(x['rinvio']),
        'words': x['rinvio'],
        'their_note': x['nota_ufficiale'],
        'their_break_date': x['data_rottura'],
        'their_repealing_link': x['link_abrogante'],
        'their_check': x['verifica'],
    })
with open(os.path.join(OUT, 'input.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

by_old, by_new = {r['id']: r for r in old}, {r['id']: r for r in new}
changes = []
for i in sorted(set(by_old) | set(by_new)):
    o, n = by_old.get(i), by_new.get(i)
    what = []
    if n is None:
        what.append('left the list')
    elif o is None:
        what.append('joined the list')
    else:
        for k, label in (('categoria', 'category'), ('classe_storica', 'class'), ('grado', 'grade')):
            if o[k] != n[k]:
                what.append(f'{label} {o[k] or "(none)"} -> {n[k] or "(none)"}')
    if what:
        changes.append({'id': i, 'pilot': pilot.get(i, ''), 'change': '; '.join(what)})
with open(os.path.join(OUT, 'input-changes.csv'), 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, fieldnames=['id', 'pilot', 'change'])
    w.writeheader()
    w.writerows(changes)
print(len(old), 'rows at', PILOT_HEAD[:7], '|', len(rows), 'rows at', HEAD[:7], '|', len(changes), 'changed |',
      sum(1 for r in rows if r['pilot']), 'pilot rows still listed')
