"""Adapter: a project's own fault file into rows in the shared shape that vlrs_check.py reads.

The column mapping is data, a map in maps/<name>.json, so another project's layout needs a new map and no new code.
Standard library only, no network.

    python3 -I -B adapt.py <map.json> <input> <out folder> [--prefix P] [--commit C] [--repo URL] [--retrieved YYYY-MM-DD]

writes <out>/formalisation.json and, for a fault layout, <out>/results/faults.jsonl, faults.csv and summary.json.
A map's templates are Python format strings over the input row's columns, plus prefix, list and line.
"""
import argparse, collections, csv, hashlib, io, json, os

SHARED = ['id', 'family', 'kind', 'basis', 'citation', 'official_url', 'words', 'target_citation', 'explanation', 'lean_decl', 'as_of']


class MapError(ValueError):
    pass


def fill(templates, values):
    out = {}
    for k, t in templates.items():
        if k == 'list':
            continue
        if isinstance(t, str):
            v = t.format(**values)
            if v:
                out[k] = v
        else:
            out[k] = t
    return out


def records(m, data):
    if m['layout'] == 'csv':
        reader = csv.DictReader(io.StringIO(data.decode('utf-8-sig')))
        cols = reader.fieldnames or []
        return cols, [(n, r) for n, r in enumerate(reader, 2)]
    if m['layout'] == 'json':
        x = json.loads(data)
        return list(x), [(1, x)]
    raise MapError(f"layout {m['layout']!r} is not csv or json")


def adapt(m, data, name, prefix):
    """Rows of one input file. name is the file's base name, matched against the map's files."""
    cols, recs = records(m, data)
    missing = [c for c in m['columns']['required'] if c not in cols]
    if missing:
        raise MapError(f'{name}: columns {missing} missing; the file has {cols}')
    known = set(m['columns']['required']) | set(m['columns']['optional'])
    per_file = m['files'].get(name, {})
    if m['files'] and not per_file:
        raise MapError(f'{name} is not a file the map {m["name"]} names: {sorted(m["files"])}')
    rows = []
    for line, r in recs:
        values = {k: ('' if v is None else v) for k, v in r.items() if k in known}
        values.update(prefix=prefix, list=per_file.get('list', ''), line=line)
        x = {'id': m['id'].format(**values)}
        x.update(fill(m['row'], values))
        x.update(fill(m['groups'].get(values.get('group', ''), {}), values))
        x.update(fill(per_file, values))
        x[m['keep']] = {k: values[k] for k in cols if k in known}
        x['his_file'], x['his_line'] = name, line
        rows.append(x)
    return rows


def write_folder(out, rows, form):
    os.makedirs(os.path.join(out, 'results'), exist_ok=True)
    with open(os.path.join(out, 'formalisation.json'), 'w', encoding='utf-8') as f:
        json.dump(form, f, ensure_ascii=False, indent=2)
        f.write('\n')
    write_rows(os.path.join(out, 'results', 'faults'), rows)
    summary = {'faults': len(rows)}
    for key, field in (('by_family', 'family'), ('by_kind', 'kind'), ('by_basis', 'basis')):
        summary[key] = dict(sorted(collections.Counter(x[field] for x in rows).items()))
    with open(os.path.join(out, 'results', 'summary.json'), 'w', encoding='utf-8') as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
        f.write('\n')


def write_rows(stem, rows):
    """stem.jsonl and stem.csv."""
    with open(stem + '.jsonl', 'w', encoding='utf-8') as f:
        for x in rows:
            f.write(json.dumps(x, ensure_ascii=False) + '\n')
    write_csv(stem + '.csv', rows)


def write_csv(path, rows):
    """The shared columns first, then the rest by name; a list or object is written as JSON in its cell."""
    cols = SHARED + sorted({k for x in rows for k in x} - set(SHARED))
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, cols, lineterminator='\n')
        w.writeheader()
        for x in rows:
            w.writerow({k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else v for k, v in x.items()})


def main():
    a = argparse.ArgumentParser()
    a.add_argument('map')
    a.add_argument('input')
    a.add_argument('out')
    a.add_argument('--prefix', default='row')
    a.add_argument('--name', help="the input's file name in its repository, if the local name differs")
    a.add_argument('--commit', default='')
    a.add_argument('--repo', default='')
    a.add_argument('--retrieved', default='')
    a.add_argument('--as-of', default='')
    o = a.parse_args()
    m = json.load(open(o.map, encoding='utf-8'))
    data = open(o.input, 'rb').read()
    name = o.name or os.path.basename(o.input)
    rows = adapt(m, data, name, o.prefix)
    jur = sorted({x['jurisdiction'] for x in rows if 'jurisdiction' in x})
    src = {'name': f'{m["name"]}: {name}', 'url': o.repo, 'file': name, 'sha256': hashlib.sha256(data).hexdigest()}
    if o.commit:
        src['commit'] = o.commit
    if o.retrieved:
        src['retrieved'] = o.retrieved
    form = {'jurisdiction': jur[0] if len(jur) == 1 else jur, 'scope': ['references'], 'as_of': o.as_of or o.retrieved,
            'sources': [src], 'levels': ['references'], 'prover': 'none (adapter only)', 'results': 'results/',
            'licence': {'note': "the rows carry the source project's locators under its licence"}}
    write_folder(o.out, rows, form)
    print(f'{len(rows)} rows from {name} into {o.out}')


if __name__ == '__main__':
    main()
