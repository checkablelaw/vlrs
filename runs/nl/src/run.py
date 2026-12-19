"""Recheck lean-dutch-law's dangling references against the register.

    python3 runs/nl/src/run.py            # all 1 079 rows and the controls
    python3 runs/nl/src/run.py --limit 50 # the first 50 rows, no controls
    python3 runs/nl/src/run.py --controls-only

Reads the lean-dutch-law clone and the caches from $RECHECK_WORK (default: work/ three folders above src/), fetching
what the cache lacks, and the readers' word checks from results/readings.csv. Writes beside src/.
"""
import argparse
import collections
import csv
import glob
import gzip
import json
import os
import random
import re
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
import bron  # noqa: E402
import recheck  # noqa: E402
import standard  # noqa: E402

LDL = os.path.join(bron.WORK, 'lean-dutch-law')
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
READINGS = os.path.join(OUT, 'results', 'readings.csv')
SEED = 20261209

LEXIFINA = ['id', 'family', 'kind', 'basis', 'citation', 'official_url', 'words', 'target_citation', 'explanation', 'lean_decl', 'as_of']
CORE = ['as_known_on', 'register', 'jurisdiction', 'source_regulation', 'source_rendition', 'source_unit', 'source_fingerprint',
        'source_span_start', 'source_span_end', 'reference_span_start', 'reference_span_end', 'source_in_force_from',
        'target_regulation', 'target_unit', 'target_last_rendition', 'target_ended_on', 'coverage_from', 'resolution',
        'resolution_case', 'undetermined_because', 'held_from', 'held_until', 'broken_by', 'broken_by_basis', 'asserted',
        'caveats', 'standard', 'target_text_in_force_from', 'target_marker_rendition', 'words_check', 'tag_number_in_words']
OWN = ['outcome', 'rule_agrees', 'source_predates_coverage', 'source_amended_by', 'target_first_missing_rendition',
       'target_marker_only', 'known_on_gap_from', 'known_on_gap_until', 'target_ended_on_depends_on_k',
       'marker_on_d_ended_on', 'bron_caveats']
COLUMNS = LEXIFINA + CORE + OWN
LISTS = {'broken_by', 'caveats', 'bron_caveats', 'words_check'}


def ldl_commit():
    return subprocess.run(['git', '-C', LDL, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()


def read_csv_gz(name):
    with gzip.open(os.path.join(LDL, 'results', name), 'rt', newline='') as f:
        return list(csv.DictReader(f))


def lean_decls():
    """(host, site, target_rid, kind, number) -> theorem name that lists the fault."""
    out = {}
    ext = re.compile(r'theorem (r_(BWB\w+?)_ext_law_\d+_nodes) : .*? = \[(.*)\] := by')
    inte = re.compile(r'theorem (r_(BWB\w+?)_int_law_\d+_faults) : .*? = \[(.*)\] := by')
    tup = re.compile(r'\(("(?:[^"\\]|\\.)*")(?:, ("(?:[^"\\]|\\.)*"))+\)')
    for fn in sorted(glob.glob(os.path.join(LDL, 'NlLaw', 'C', '*.lean'))):
        with open(fn) as f:
            for line in f:
                if not line.startswith('theorem r_') or '= []' in line:
                    continue
                m = ext.match(line) or inte.match(line)
                if not m:
                    continue
                name, host, body = m.group(1), m.group(2), m.group(3)
                for t in tup.finditer(body):
                    parts = [json.loads(p) for p in re.findall(r'"(?:[^"\\]|\\.)*"', t.group(0))]
                    if '_ext_' in name and len(parts) == 4:
                        out.setdefault((host, parts[0], parts[1], parts[2], parts[3]), name)
                    elif '_int_' in name and len(parts) == 3:
                        out.setdefault((host, parts[0], host, parts[1], parts[2]), name)
    return out


def split_target(t):
    rid, kind, num = t.split(' ', 2)
    return rid, kind, num


def to_refs(rows):
    """Number the rows and count repeated (host, site, doc) so each finds its own tag in the source."""
    seen = collections.Counter()
    refs = []
    for r in rows:
        key = (r['host'], r['site'], r['doc'], r['text'])
        rid, kind, num = split_target(r['target'])
        refs.append({'row': r, 'host': r['host'], 'site': r['site'], 'doc': r['doc'], 'words': r['text'], 'occurrence': seen[key],
                     'target_rid': rid, 'target_kind': kind, 'target_num': num})
        seen[key] += 1
    return refs


def official_url(r):
    link = r['link']
    return link if '&g=' in link else link + '&g=' + recheck.SNAPSHOT


def make_row(rid_id, ref, res, decls):
    r = ref['row']
    tgt = ref['target_rid']
    out = {
        'id': rid_id,
        'citation': f"{r['citeertitel'] or recheck.title_of(r['host'])} ({r['host']}), {r['site']}",
        'official_url': official_url(r),
        'words': r['text'],
        'target_citation': f"{recheck.title_of(tgt)} ({tgt}), {ref['target_kind']} {ref['target_num']}",
        'lean_decl': decls.get((r['host'], r['site'], tgt, ref['target_kind'], ref['target_num']), ''),
        'as_of': recheck.SNAPSHOT,
        'as_known_on': recheck.AS_KNOWN_ON,
    }
    out.update(res)
    return {c: out.get(c, '') for c in COLUMNS}


def load_words_check():
    """Rows whose words every reader found do not cite the target (core 6.2). A split or an unsure keeps the row's result."""
    by_row = collections.defaultdict(list)
    with open(READINGS, newline='') as f:
        for r in csv.DictReader(f):
            by_row[r['id']].append(r)
    return {rid: {'cites_target': False, 'basis': 'reading', 'by': '; '.join(r['by'] for r in rs), 'on': max(r['on'] for r in rs)}
            for rid, rs in by_row.items() if all(r['cites_target'] == 'no' for r in rs)}


WORDS_CHECK = load_words_check()


def run_refs(refs, ids, decls, label):
    """Rows, and beside each the reference of core 6 for references.jsonl."""
    rows, references = [], []
    t0 = time.time()
    for i, (ref, rid_id) in enumerate(zip(refs, ids)):
        res = recheck.check(ref)
        reference = standard.annotate(ref, res)
        reference = {'id': rid_id, **reference}
        check = WORDS_CHECK.get(rid_id)
        if check:
            reference.pop('resolution', None)
            reference['words_check'] = check
            res.update(words_check=check, outcome='not_cited', resolution='', resolution_case='', undetermined_because='',
                       family='', kind='', basis='reading', rule_agrees='', target_ended_on='', target_last_rendition='',
                       target_marker_rendition='', held_from='', held_until='', broken_by=[], broken_by_basis='',
                       marker_on_d_ended_on='',
                       caveats=[c for c in res['caveats'] if c['kind'] not in ('act_inferred', 'source_before_coverage', 'printed_in_future_text')])
            res['explanation'] = f"not cited: every reading of the words found that they do not cite the target (core 6.2), by {check['by']}; see results/readings.csv"
        rows.append(make_row(rid_id, ref, res, decls))
        references.append(reference)
        if (i + 1) % 25 == 0:
            print(f'{label}: {i + 1}/{len(refs)}  fetched {bron.stats["fetched"]} cached {bron.stats["cached"]}  {time.time() - t0:.0f}s', flush=True)
    return rows, references


def csv_row(r):
    return {k: (json.dumps(v, ensure_ascii=False, separators=(',', ':')) if v else '') if k in LISTS else str(v).lower() if isinstance(v, bool) else v
            for k, v in r.items()}


def json_row(r):
    """Core 11.1: an optional member that holds nothing is left out."""
    return {k: v for k, v in r.items() if v not in ('', None, [])}


def write_table(rows, path_base, jsonl=False):
    os.makedirs(os.path.dirname(path_base), exist_ok=True)
    with open(path_base + '.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(csv_row(r) for r in rows)
    if jsonl:
        write_jsonl(rows, path_base + '.jsonl', json_row)


def write_jsonl(items, path, shape=lambda x: x):
    with open(path, 'w') as f:
        for x in items:
            f.write(json.dumps(shape(x), ensure_ascii=False) + '\n')


def summary(rows, classes, total_expected, commit):
    c = lambda k: dict(sorted(collections.Counter(r[k] or '(none)' for r in rows).items()))
    faults = [r for r in rows if r['resolution'] in standard.FAULT]
    return {
        'standard': standard.STANDARD,
        'resolutions': dict(sorted(collections.Counter(r['resolution'] for r in rows if r['resolution']).items())),
        'not_cited': sum(1 for r in rows if r['outcome'] == 'not_cited'),
        'resolution_cases': dict(collections.Counter(r['resolution_case'] for r in rows if r['resolution_case'])),
        'undetermined_because': dict(collections.Counter(r['undetermined_because'] or '(none in the closed list)' for r in rows if r['resolution'] == 'undetermined')),
        'broken_by_basis': dict(collections.Counter(r['broken_by_basis'] for r in faults if r['broken_by_basis'])),
        'rule_agrees': c('rule_agrees'),
        'caveats': dict(collections.Counter(cv['kind'] for r in rows for cv in r['caveats'])),
        'as_of': recheck.SNAPSHOT,
        'as_known_on': recheck.AS_KNOWN_ON,
        'source': {'lean_dutch_law_commit': commit, 'list': 'results/dangling-refs.csv.gz, ctx=law, status=dangling'},
        'rows': len(rows),
        'rows_expected': total_expected,
        'by_outcome_recheck_rule': c('outcome'),
        'faults': len(faults),
        'by_family': dict(collections.Counter(r['family'] for r in faults)),
        'by_kind': dict(collections.Counter(r['kind'] for r in faults)),
        'by_basis': dict(collections.Counter(r['basis'] for r in faults)),
        'by_resolution_and_class': {f'{o}|{k}': n for (o, k), n in sorted(collections.Counter((r['resolution'], cls) for r, cls in zip(rows, classes)).items())},
        'source_predates_coverage': dict(collections.Counter(r['source_predates_coverage'] or '(unknown)' for r in faults)),
        'rows_with_bron_caveats': sum(1 for r in rows if r['bron_caveats']),
        'target_marker_only': dict(collections.Counter(r['resolution'] for r in rows if r['target_marker_only'] == 'true')),
        'known_on_gap_at_end_of_P': dict(collections.Counter(r['resolution_case'] or r['resolution'] for r in rows if r['known_on_gap_from'])),
        'source_in_known_on_gap': sum(1 for r in rows if 'falls in a known-on gap' in r['explanation']),
        'tag_number_not_in_words': {'total': sum(1 for r in rows if not r['tag_number_in_words']),
                                    **collections.Counter(r['resolution'] or 'not_cited' for r in rows if not r['tag_number_in_words'])},
        'dangling_by_tag_number_in_words': {str(k).lower(): v for k, v in collections.Counter(r['tag_number_in_words'] for r in rows if r['resolution'] == 'dangling').items()},
        'marker_on_d_differs': dict(collections.Counter(r['resolution_case'] for r in rows if r['marker_on_d_ended_on'])),
        'bron_requests': dict(bron.stats),
    }


def sha256_file(path):
    import hashlib
    with open(path, 'rb') as f:
        return hashlib.sha256(f.read()).hexdigest()


def write_formalisation(commit, rows):
    targets = sorted({r['target_regulation'] for r in rows})
    cov = []
    for rid in targets:
        if recheck.regulation(rid)['error']:
            continue
        c = standard.coverage(rid)
        if c['from']:
            cov.append({'regulation': rid, **c})
    days = sorted(a['fetched_at'][:10] for a in (recheck.regulation(rid)['answer'] for rid in targets) if a.get('fetched_at'))
    doc = {
        'jurisdiction': 'NL',
        'scope': ['constitution', 'statutes', 'regulations', 'treaties'],
        'as_of': recheck.SNAPSHOT,
        'as_known_on': recheck.AS_KNOWN_ON,
        'sources': [
            {'name': 'lean-dutch-law, list of dangling references', 'url': 'https://github.com/degrootruben/lean-dutch-law',
             'commit': commit, 'file': 'results/dangling-refs.csv.gz',
             'sha256': sha256_file(os.path.join(LDL, 'results', 'dangling-refs.csv.gz')), 'retrieved': '2026-12-10'},
            {'name': 'Basiswettenbestand, read through the Bron API', 'register': 'bwb', 'url': bron.BASE,
             'retrieved': (days[0] if days[0] == days[-1] else f'{days[0]} to {days[-1]}') if days else '',
             'note': 'Each answer is kept under work/cache/bron/ with its URL and fetch time; each row names the SHA-256 of the source document it cites (source_fingerprint). The register\'s manifests are not pinned by digest: Bron answers their contents, not their bytes.'},
        ],
        'levels': ['references'],
        'prover': 'none (register lookups)',
        'results': 'results/',
        'licence': {'code': 'MIT', 'data': 'CC0-1.0'},
        'coverage': cov,
        'register_starts': '2002-01-01',
    }
    with open(os.path.join(OUT, 'formalisation.json'), 'w') as f:
        json.dump(doc, f, indent=2, ensure_ascii=False)


def controls(decls):
    """25 sound references, and 25 seeded faults made from 25 other sound references."""
    rng = random.Random(SEED)
    tagged = [r for r in read_csv_gz('all-tagged-refs.csv.gz')
              if r['ctx'] == 'law' and r['status'] == 'ok' and r['class'] in ('internal', 'external')
              and r['target'].split(' ')[1:2] == ['artikel']]
    pick = rng.sample(range(len(tagged)), 50)
    sound = [tagged[i] for i in pick[:25]]
    seeded_src = [tagged[i] for i in pick[25:]]
    sound_refs = to_refs(sound)
    seeded_refs = to_refs(seeded_src)
    for ref in seeded_refs:
        ref['seeded_from'] = ref['target_num']
        ref['target_num'] = ref['target_num'] + 'zq'
    a, _ = run_refs(sound_refs, [f'nl-ctl-sound-{i + 1:02d}' for i in range(25)], decls, 'controls sound')
    b, _ = run_refs(seeded_refs, [f'nl-ctl-seeded-{i + 1:02d}' for i in range(25)], decls, 'controls seeded')
    for row, ref in zip(b, seeded_refs):
        row['explanation'] = f"seeded: original target artikel {ref['seeded_from']}, changed to {ref['target_num']}. " + row['explanation']
    d = os.path.join(OUT, 'controls')
    write_table(a, os.path.join(d, 'sound'))
    write_table(b, os.path.join(d, 'seeded'), jsonl=True)

    def tally(rows, outcome, resolution):
        return {'passed_recheck_rule': sum(1 for r in rows if r['outcome'] == outcome),
                'passed_core_rule': sum(1 for r in rows if r['resolution'] == resolution),
                'outcomes': dict(collections.Counter(r['outcome'] for r in rows)),
                'resolutions': dict(collections.Counter(r['resolution'] for r in rows))}
    res = {'seed': SEED, 'population': f'{len(tagged)} tagged references in law text, status ok, target an artikel',
           'sound': {'n': 25, 'expected': ['resolves_on_snapshot', 'resolved'], **tally(a, 'resolves_on_snapshot', 'resolved')},
           'seeded': {'n': 25, 'expected': ['dangling_on_every_held_date', 'dangling'], 'mutation': "target artikel number + 'zq'",
                      **tally(b, 'dangling_on_every_held_date', 'dangling')}}
    with open(os.path.join(d, 'controls.json'), 'w') as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--limit', type=int)
    ap.add_argument('--controls-only', action='store_true')
    args = ap.parse_args()

    commit = ldl_commit()
    decls = lean_decls()
    if args.controls_only:
        controls(decls)
        return
    rows = [r for r in read_csv_gz('dangling-refs.csv.gz') if r['ctx'] == 'law' and r['status'] == 'dangling']
    assert len(rows) == 1079, len(rows)
    refs = to_refs(rows)
    ids = [f'nl-ldl-{i + 1:04d}' for i in range(len(refs))]
    if args.limit:
        refs, ids = refs[:args.limit], ids[:args.limit]
    out, references = run_refs(refs, ids, decls, 'rows')
    res_dir = os.path.join(OUT, 'results')
    is_fault = [r['resolution'] in standard.FAULT for r in out]
    write_table([r for r, f in zip(out, is_fault) if f], os.path.join(res_dir, 'faults'), jsonl=True)
    write_table([r for r, f in zip(out, is_fault) if not f], os.path.join(res_dir, 'not-faults'))
    write_jsonl([x for x, f in zip(references, is_fault) if not f], os.path.join(res_dir, 'references.jsonl'))
    write_table([r for r in out if r['rule_agrees'] == 'false'], os.path.join(res_dir, 'rule-differences'))
    s = summary(out, [ref['row']['class'] for ref in refs], 1079, commit)
    s['partial'] = bool(args.limit)
    s['review'] = "Every tag's words read by Grok 4.7 and Claude Opus 5.5, each alone; 150 sampled results read by both against the publisher's pages."
    write_formalisation(commit, out)
    with open(os.path.join(res_dir, 'summary.json'), 'w') as f:
        json.dump(s, f, indent=2, ensure_ascii=False)
    print(json.dumps(s, indent=2, ensure_ascii=False))
    if not args.limit:
        controls(decls)


if __name__ == '__main__':
    main()
