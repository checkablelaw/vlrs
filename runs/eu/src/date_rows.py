"""Date lean-eu-law's reference rows by Cellar's metadata, with this run's reader as it stands.

    RECHECK_WORK=$PWD/work python3 -I -B runs/eu/src/date_rows.py pilot|all

Reads results/faults.jsonl and EuLaw/Time/*.lean of lean-eu-law at HIS_COMMIT, checked out as sources/lean-eu-law/ in
the work folder. Writes lean-eu-law/rows-<mode>.jsonl in the work folder.
For each row: S and the target's end from Cellar (register_pilot.meta), the result by register_pilot.decide, and his own
dates beside them. No text is read, so the act as adopted is not checked (adopted=None). REGISTER_OFFLINE=1 replays.
"""
import glob
import json
import os
import random
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import register as R  # noqa: E402
from register_pilot import D, decide, meta, source_day, title_day  # noqa: E402

HIS = os.path.join(R.WORK, 'sources', 'lean-eu-law')
HIS_COMMIT = 'b6e8ae52e89fa0f2d51a2c779df9f63ddd77fa6f'
SEED = 20261211
OUT = os.path.join(R.WORK, 'lean-eu-law')
LIFE = re.compile(r'⟨"([^"]+)", (none|some ⟨(\d+), (\d+), (\d+)⟩), (none|some ⟨(\d+), (\d+), (\d+)⟩), (none|some "([^"]*)")⟩')


def day(y, m, d):
    return f'{int(y):04d}-{int(m):02d}-{int(d):02d}' if y else ''


def lifespans():
    out = {}
    for p in sorted(glob.glob(os.path.join(HIS, 'EuLaw', 'Time', '*.lean'))):
        for m in LIFE.finditer(open(p, encoding='utf-8').read()):
            out[m.group(1)] = (day(*m.group(3, 4, 5)), day(*m.group(7, 8, 9)), m.group(11) or '')
    return out


def main():
    mode = sys.argv[1]
    head = subprocess.run(['git', '-C', HIS, 'rev-parse', 'HEAD'], capture_output=True, text=True).stdout.strip()
    if head != HIS_COMMIT:
        sys.exit(f'lean-eu-law is at {head}, not {HIS_COMMIT}')
    rows = [json.loads(l) for l in open(os.path.join(HIS, 'results', 'faults.jsonl'), encoding='utf-8')]
    idx = sorted(random.Random(SEED).sample(range(len(rows)), 60)) if mode == 'pilot' else range(len(rows))
    life = lifespans()
    metas, out = {}, []
    for n, i in enumerate(idx):
        o = rows[i]
        t = metas.setdefault(o['dst_celex'], {**meta(o['dst_celex']), 'title': title_day(o['dst_title'])})
        s = metas.setdefault(o['src_celex'], {**meta(o['src_celex']), 'title': title_day(o['src_title'])})
        res, case, ended, why = decide(o, t, s, None)
        sl, tl = life.get(o['src_act'], ('', '', '')), life.get(o['dst_act'], ('', '', ''))
        out.append({'his_id': o['id'], 'his_line': i + 1, 'context': o['context'], 'scope': o['scope'],
                    'src_act': o['src_act'], 'src_celex': o['src_celex'], 'src_title': o['src_title'], 'src_par': o['src_par'],
                    'dst_act': o['dst_act'], 'dst_celex': o['dst_celex'], 'dst_title': o['dst_title'], 'dst_par': o['dst_par'],
                    'words': o['words'], 'lean_module': o['lean_module'],
                    'his_repealed_date': o['repealed_date'], 'his_repealed_by': o['repealed_by'],
                    'his_src_valid_from': sl[0], 'his_dst_valid_until': tl[1], 'his_dst_repealed_by': tl[2],
                    'cellar_src_entry_into_force': s['entry_into_force'], 'cellar_src_known': s['known'],
                    'cellar_dst_known': t['known'], 'cellar_dst_in_force': t['in_force'],
                    'cellar_dst_end_of_validity': t['end_of_validity'], 'cellar_dst_entry_into_force': t['entry_into_force'],
                    'cellar_dst_repealed_by': t['repealed_by'],
                    'S': source_day(s) or '', 'result': res, 'case': case, 'target_ended_on': ended, 'explanation': why,
                    'calls': t['calls'] + s['calls']})
        if n % 500 == 0:
            print(n, o['id'], R.stats, flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f'rows-{mode}.jsonl'), 'w', encoding='utf-8') as f:
        for x in out:
            f.write(json.dumps(x, ensure_ascii=False, sort_keys=True) + '\n')
    print(len(out), 'rows; register', R.stats, 'D', D)


if __name__ == '__main__':
    main()
