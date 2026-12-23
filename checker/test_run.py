"""Tests for `checker/run <run-folder>`. Run them with `checker/test`.

Each test copies checker/fixtures/nl-2026-12-09, changes one thing and runs the checker on the copy, with every request blocked.
When CHECK names Checkable CLI's `check` binary, or `check` is on the PATH, the last test compares both outputs.
"""
import json
import os
import shutil
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
RUN = os.path.join(HERE, 'fixtures', 'nl-2026-12-09')
OFFLINE = {**os.environ, 'http_proxy': 'http://127.0.0.1:9', 'https_proxy': 'http://127.0.0.1:9', 'no_proxy': ''}


def checker(folder):
    p = subprocess.run([os.path.join(HERE, 'run'), folder], capture_output=True, text=True, env=OFFLINE)
    return p.returncode, p.stdout


class RunFolder(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.run = os.path.join(self.tmp, 'nl')
        shutil.copytree(RUN, self.run)

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def edit_first_row(self, change):
        path = os.path.join(self.run, 'results', 'faults.jsonl')
        with open(path, encoding='utf-8') as f:
            rows = f.read().split('\n')
        row = json.loads(rows[0])
        change(row)
        rows[0] = json.dumps(row, ensure_ascii=False)
        with open(path, 'w', encoding='utf-8') as f:
            f.write('\n'.join(rows))

    def test_a_run_that_holds_passes_offline(self):
        code, out = checker(self.run)
        lines = out.splitlines()
        self.assertEqual(code, 0)
        self.assertEqual(lines[0], "checking a run's folder")
        self.assertNotIn('FAIL', out)
        rows = 0
        for name in ('results/faults.jsonl', 'controls/seeded.jsonl', 'results/references.jsonl'):
            with open(os.path.join(self.run, name), encoding='utf-8') as f:
                rows += sum(1 for l in f if l.strip())
        self.assertEqual(lines[-1], f'{rows} row(s), {len(lines) - 2} check(s), 0 failure(s)')

    def test_a_line_that_is_not_i_json_is_refused_by_its_code(self):
        path = os.path.join(self.run, 'controls', 'seeded.jsonl')
        with open(path, 'a', encoding='utf-8') as f:
            f.write('\n{"id": "a", "id": "b"}\n{"x": NaN}\n{"x": 1e400}\n{"x": "\\ud800"}\n{\n')
        with open(path, encoding='utf-8') as f:
            n = sum(1 for _ in f) - 4
        code, out = checker(self.run)
        self.assertEqual(code, 1)
        for i, why in enumerate(['duplicate_name', 'not_json', 'not_finite', 'lone_surrogate', 'not_json']):
            self.assertIn(f'FAIL controls/seeded.jsonl line {n + i}\n    is not JSON: {why}\n', out)

    def test_a_broken_fault_row_fails_and_is_named(self):
        self.edit_first_row(lambda r: r.update(source_fingerprint='sha256:ABC'))
        code, out = checker(self.run)
        self.assertEqual(code, 1)
        self.assertIn('FAIL results/faults.jsonl line 1 against fault-row.schema.json\n', out)
        self.assertIn('ok   results/faults.jsonl line 2 against fault-row.schema.json\n', out)
        self.assertTrue(out.endswith(' check(s), 1 failure(s)\n'))

    def test_a_missing_file_fails(self):
        os.remove(os.path.join(self.run, 'controls', 'seeded.jsonl'))
        code, out = checker(self.run)
        self.assertEqual(code, 1)
        self.assertIn('FAIL controls/seeded.jsonl\n    missing\n', out)

    def test_a_row_naming_another_version_fails(self):
        self.edit_first_row(lambda r: r.update(standard='0.1.0-alpha.1'))
        code, out = checker(self.run)
        self.assertEqual(code, 1)
        self.assertIn('ok   results/faults.jsonl line 1 against fault-row.schema.json\n', out)
        self.assertRegex(out, r'FAIL results/faults\.jsonl line 1 names the version checked, \S+\n    names 0\.1\.0-alpha\.1, not ')

    def name_version(self, version):
        for name in ('results/faults.jsonl', 'controls/seeded.jsonl'):
            path = os.path.join(self.run, name)
            with open(path, encoding='utf-8') as f:
                rows = [json.loads(l) for l in f if l.strip()]
            with open(path, 'w', encoding='utf-8') as f:
                f.write(''.join(json.dumps({**r, 'standard': version}, ensure_ascii=False) + '\n' for r in rows))

    def test_a_row_that_breaks_a_rule_fails_from_beta_2_on(self):
        self.name_version('0.1.0-beta.2')
        code, out = checker(self.run)
        self.assertEqual(code, 1)
        self.assertEqual(out.count('FAIL'), 50)
        self.assertEqual(out.count("words_check: 'read_by' is a required property"), 48)
        for line in (127, 130):
            self.assertIn(f'FAIL results/faults.jsonl line {line} meets the rules of 10.5\n    rule 5: target_ended_on 2002-04-01 is coverage_from, without ended_on_coverage_start\n', out)
        self.assertIn('ok   results/faults.jsonl line 1 meets the rules of 10.5\n', out)
        self.assertIn('ok   results/references.jsonl line 1 meets the rules of 10.5\n', out)
        self.assertIn('ok   every id once in the three files, rule 6 of 10.5\n', out)
        self.edit_first_row(lambda r: r.update(as_of='1800-01-01'))
        code, out = checker(self.run)
        self.assertEqual(code, 1)
        self.assertIn('ok   results/faults.jsonl line 1 against fault-row.schema.json\n', out)
        self.assertRegex(out, r'FAIL results/faults\.jsonl line 1 meets the rules of 10\.5\n    rule 4: source_in_force_from \S+ is after as_of 1800-01-01 without not_commenced\n')

    def test_a_reference_read_by_no_one_breaks_rule_11(self):
        self.name_version('0.1.0-beta.2')
        path = os.path.join(self.run, 'results', 'references.jsonl')
        with open(path, encoding='utf-8') as f:
            rows = f.read().split('\n')

        def first(change):
            row = json.loads(rows[0])
            change(row)
            with open(path, 'w', encoding='utf-8') as f:
                f.write('\n'.join([json.dumps(row, ensure_ascii=False)] + rows[1:]))
            return checker(self.run)[1]

        out = first(lambda r: r['resolution'].update(basis='reading'))
        self.assertIn('FAIL results/references.jsonl line 1 meets the rules of 10.5\n    rule 11: basis reading, asserted register, without read_by\n', out)
        out = first(lambda r: (r['resolution'].update(basis='reading'), r.update(read_by={'kind': 'model'})))
        self.assertIn('ok   results/references.jsonl line 1 meets the rules of 10.5\n', out)

    def test_a_folder_naming_beta_1_is_checked_against_beta_1(self):
        self.edit_first_row(lambda r: r.update(as_of='1800-01-01'))
        code, out = checker(self.run)
        self.assertEqual(code, 0)
        self.assertIn('ok   results/faults.jsonl line 1 names the version checked, 0.1.0-beta.1\n', out)
        self.assertNotIn('10.5', out)

    def test_an_unknown_rows_file_fails(self):
        shutil.copy(os.path.join(self.run, 'results', 'faults.jsonl'), os.path.join(self.run, 'results', 'extra.jsonl'))
        code, out = checker(self.run)
        self.assertEqual(code, 1)
        self.assertIn('FAIL results/extra.jsonl\n    holds rows the checker does not read\n', out)

    def test_a_formalisation_that_is_not_json_cannot_be_checked(self):
        with open(os.path.join(self.run, 'formalisation.json'), 'w') as f:
            f.write('{')
        code, out = checker(self.run)
        self.assertEqual(code, 2)
        self.assertEqual(out, '')

    def test_a_folder_without_formalisation_is_refused_not_read_as_a_cache(self):
        os.remove(os.path.join(self.run, 'formalisation.json'))
        before = sorted(os.listdir(self.run))
        p = subprocess.run([os.path.join(HERE, 'run'), self.run], capture_output=True, text=True, env=OFFLINE)
        self.assertEqual(p.returncode, 2)
        self.assertEqual(p.stdout, '')
        self.assertIn("neither a standard's folder nor a run's folder", p.stderr)
        self.assertEqual(sorted(os.listdir(self.run)), before)

    def test_checkable_cli_prints_the_same_lines(self):
        check = os.environ.get('CHECK') or shutil.which('check')
        if not check:
            self.skipTest('no check binary: set CHECK to Checkable CLI')
        p = subprocess.run([check, 'law', self.run], capture_output=True, text=True, env=OFFLINE)
        self.assertEqual((p.returncode, p.stdout), checker(self.run))


if __name__ == '__main__':
    unittest.main(verbosity=2)
