"""Read eu-law-lean's generated datasets as text and write runs/eu/input.csv.

    python3 -I -B runs/eu/src/extract.py

Reads only work/sources/eu-law-lean/ (a read-only copy at the commit in SOURCE.md). Runs none of its code.
The checker's rule (EuLawLean/CrossRef/Basic.lean, isDangling and statusOf) is applied again here, so the
counts can be compared with the README's table and with the statuses All.lean states.
"""
import csv
import os
import re
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
SRC = os.path.join(os.environ.get('RECHECK_WORK') or os.path.join(ROOT, 'work'), 'sources', 'eu-law-lean')
DATA = os.path.join(SRC, 'EuLawLean', 'CrossRef', 'Data')
OUT = os.path.join(ROOT, 'runs', 'eu')
DOMAINS = ['Digital', 'Consumer', 'Transport', 'Agriculture']
README_TABLE = {'Digital': (458, 62, 9), 'Consumer': (197, 35, 6), 'Transport': (66, 20, 3), 'Agriculture': (820, 106, 20)}

ACT = re.compile(r'\{ celex := ⟨"([^"]+)"⟩, title := "((?:[^"\\]|\\.)*)",\s*inForce := (true|false), repealedBy := (?:none|some ⟨"([^"]+)"⟩)'
                 r'(?:, invalidatedBy := some "([^"]+)")? \}')
CIT = re.compile(r'^  ⟨⟨"([^"]+)"⟩, ⟨"([^"]+)"⟩, \.(\w+)⟩', re.M)
CLAUSE = re.compile(r'\{ act := ⟨"([^"]+)"⟩, article := "((?:[^"\\]|\\.)*)",\s*covers := \[([^\]]*)\]', re.S)


def block(text, name):
    i = text.index(f'def {name} ')
    j = text.find('\ndef ', i + 1)
    return text[i:j if j > 0 else len(text)]


def load(fn):
    text = open(fn, encoding='utf-8').read()
    acts = {}
    for m in ACT.finditer(block(text, 'acts')):
        acts[m.group(1)] = {'title': m.group(2), 'in_force': m.group(3) == 'true', 'repealed_by': m.group(4), 'invalidated_by': m.group(5)}
    b = block(text, 'citations')
    off = text.index(b)
    cits = []
    for m in CIT.finditer(b):
        cits.append({'source': m.group(1), 'target': m.group(2), 'kind': m.group(3), 'line': text.count('\n', 0, off + m.start()) + 1})
    clauses = [{'act': m.group(1), 'article': m.group(2), 'covers': re.findall(r'⟨"([^"]+)"⟩', m.group(3))}
               for m in CLAUSE.finditer(block(text, 'clauses'))]
    return text, acts, cits, clauses


def chain(acts, c):
    out = []
    for _ in range(len(acts)):
        r = (acts.get(c) or {}).get('repealed_by')
        if not r:
            break
        out.append(r)
        c = r
    return out


def status(acts, clauses, c):
    """EuLaw.CrossRef.statusOf, line by line."""
    if c['kind'] == 'amends':
        return 'spentAmendment', ''
    inv = (acts.get(c['target']) or {}).get('invalidated_by')
    if inv:
        return 'invalidated', inv
    ch = chain(acts, c['target'])
    if not ch:
        return 'noSuccessor', ''
    last = ch[-1]
    if last == c['source']:
        return 'supersededBySource', last
    links = list(zip([c['target']] + ch, ch))
    if all(any(cl['act'] == r and a in cl['covers'] for cl in clauses) for a, r in links):
        return ('covered' if (acts.get(last) or {}).get('in_force') else 'replacedWithoutClause'), last
    return 'replacedWithoutClause', last


def dangling(acts, c):
    s, t = acts.get(c['source']), acts.get(c['target'])
    return c['kind'] not in ('repeals', 'implicitlyRepeals') and bool(s and t and s['in_force'] and not t['in_force'])


COVERED = {'covered', 'spentAmendment', 'supersededBySource'}

PRELIM = 'reports/2026-12-all-eu-law-dangling-references-preliminary.md'
# The 9 hand-verified class A cases, one row per source unit and target act, units as the report's prose names them.
CLASS_A = [
    (1, 59, '32013R0229', 'art. 15(2)(d)', '32009R0073', 'art. 2(d)'),
    (1, 59, '32013R0229', 'art. 22(1)', '32009R0073', 'art. 141'),
    (2, 70, '32019R1149', 'art. 24(1)', '32013R1271', ''),
    (2, 70, '32019R1149', 'art. 25(9)', '32013R1271', ''),
    (2, 70, '32019R1149', 'art. 29', '32013R1271', ''),
    (3, 78, '32011R0142', 'art. 25(2)(e)(i)', '32010R0206', 'annex II, part 1'),
    (3, 78, '32011R0142', 'annex XIV', '32010R0206', 'annex II, part 1'),
    (3, 78, '32011R0142', 'annex XV', '32010R0206', 'annex II, part 1'),
    (4, 85, '32002L0032', 'art. 1', '31976L0895', ''),
    (4, 85, '32002L0032', 'art. 1', '31986L0362', ''),
    (4, 85, '32002L0032', 'art. 1', '31986L0363', ''),
    (4, 85, '32002L0032', 'art. 1', '31990L0642', ''),
    (5, 91, '31998L0024', 'art. 1(5)', '31994L0055', ''),
    (5, 91, '31998L0024', 'art. 1(5)', '31996L0049', ''),
    (6, 97, '31994R2100', 'art. 14(3)', '31992R1765', ''),
    (7, 105, '32013R0409', 'art. 14(1)', '32006R1794', ''),
    (7, 105, '32013R0409', 'art. 14(2)', '32006R1794', ''),
    (8, 113, '32010R0578', 'art. 21(2)', '32006R1670', 'art. 2'),
    (8, 113, '32010R0578', 'annex II', '32006R1670', 'art. 2'),
    (9, 121, '32021R2115', 'art. 3(14)', '32014R0702', 'art. 2(20)'),
]


def main():
    rows, problems = [], []
    for d in DOMAINS:
        fn = os.path.join(DATA, f'{d}.lean')
        _, acts, cits, clauses = load(fn)
        found = [c for c in cits if dangling(acts, c)]
        uncovered = 0
        for c in found:
            st, repl = status(acts, clauses, c)
            uncovered += st not in COVERED
            rows.append({'list': d.lower(), 'reported_as': 'not_covered' if st not in COVERED else 'covered', 'checker_status': st,
                         'replacement': repl, **c, 'file': f'EuLawLean/CrossRef/Data/{d}.lean'})
        got = (len(cits), len(found), uncovered)
        print(f'{d}: edges {got[0]}, findings {got[1]}, not covered {got[2]}; README {README_TABLE[d]}')
        if got != README_TABLE[d]:
            problems.append(f'{d}: {got} differs from the README {README_TABLE[d]}')
        for r in rows:
            if r['list'] == d.lower():
                r['source_title'] = acts[r['source']]['title']
                r['target_title'] = acts[r['target']]['title']
    text, acts, cits, clauses = load(os.path.join(DATA, 'All.lean'))
    n = int(re.search(r'def candidateCount : Nat := (\d+)', text).group(1))
    expected = re.findall(r'^  \.(\w+)', block(text, 'expected'), re.M)
    print(f'All: citations {len(cits)}, candidates {n}, expected statuses {len(expected)}')
    if len(expected) != len(cits):
        problems.append(f'All: {len(expected)} statuses for {len(cits)} citations')
    for i, c in enumerate(cits):
        st, repl = status(acts, clauses, c)
        if st != expected[i]:
            problems.append(f'All line {c["line"]}: recomputed {st}, stated {expected[i]}')
        rows.append({'list': 'all', 'reported_as': 'operative_candidate' if i < n else 'sample_other', 'checker_status': expected[i],
                     'replacement': repl, **c, 'file': 'EuLawLean/CrossRef/Data/All.lean',
                     'source_title': acts[c['source']]['title'], 'target_title': acts[c['target']]['title']})
    titles = {r['source']: r['source_title'] for r in rows} | {r['target']: r['target_title'] for r in rows}
    for case, line, s, su, t, tu in CLASS_A:
        rows.append({'list': 'class_a', 'reported_as': f'class_a_case_{case}', 'checker_status': '', 'replacement': '',
                     'source': s, 'target': t, 'kind': 'cites', 'source_unit': su, 'target_unit': tu, 'file': PRELIM, 'line': line,
                     'source_title': titles.get(s, ''), 'target_title': titles.get(t, ''), 'unit_from': 'reading: the report names the units in prose'})
    pairs = {}
    for r in rows:
        pairs.setdefault((r['source'], r['target']), set()).add(r['list'])
    lists = ['digital', 'consumer', 'transport', 'agriculture', 'all', 'class_a']
    for a in lists:
        own = {p for p, ls in pairs.items() if a in ls}
        print(f'{a}: {sum(r["list"] == a for r in rows)} rows, {len(own)} distinct pairs; shared with '
              + ', '.join(f'{b} {sum(1 for p in own if b in pairs[p])}' for b in lists if b != a))
    for i, r in enumerate(rows, 1):
        r['id'] = f'eu-ell-{i:04d}'
    cols = ['id', 'list', 'reported_as', 'checker_status', 'source', 'source_unit', 'target', 'target_unit', 'words', 'kind',
            'replacement', 'source_title', 'target_title', 'file', 'line', 'unit_from']
    with open(os.path.join(OUT, 'input.csv'), 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore')
        w.writeheader()
        for r in rows:
            w.writerow({'source_unit': '', 'target_unit': '', 'words': '', 'unit_from': 'none: the dataset is act to act', **r})
    print(f'{len(rows)} rows written')
    for p in problems:
        print('PROBLEM', p)
    return 1 if problems else 0


if __name__ == '__main__':
    sys.exit(main())
