"""python3 -I -B runs/eu/src/test_register.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from register_pilot import apply_reading, decide, source_day, title_day  # noqa: E402

TARGET = {'known': True, 'in_force': ['0'], 'end_of_validity': ['2005-06-30'], 'document': ['1999-03-01']}


def src(eif, document=('2009-11-30',)):
    return {'entry_into_force': list(eif), 'document': list(document)}


class SourceDay(unittest.TestCase):
    def test_placeholder_is_no_entry_into_force(self):
        res, case, ended, why = decide({}, TARGET, src(['1001-01-01', '2009-12-23']), True)
        self.assertEqual((res, case, ended), ('resolved_at_other_date', 'ended_before_source', '2005-07-01'))
        self.assertIn('S is 2009-12-23', why)

    def test_any_placeholder_leaves_s_unknown(self):
        for p in ('1001-01-01', '1002-02-02', '1900-01-01'):
            res, case, _, why = decide({}, TARGET, src([p]), True)
            self.assertEqual((res, case), ('undetermined', 'source_date_unknown'), p)
            self.assertIn(p, why)

    def test_application_date_before_the_act_is_not_s(self):
        s = src(['2010-02-01', '2013-09-01', '2014-04-25'], ['2014-03-11'])
        self.assertEqual(source_day(s), '2014-04-25')

    def test_no_date_on_or_after_the_act_leaves_s_unknown(self):
        res, case, _, why = decide({}, TARGET, src(['2008-01-01'], ['2009-11-30']), True)
        self.assertEqual((res, case), ('undetermined', 'source_date_unknown'))
        self.assertIn('2009-11-30', why)

    def test_the_date_the_title_prints_is_a_floor_too(self):
        s = {**src(['2001-12-03'], ['2001-12-03']), 'title': ['2001-12-04']}
        self.assertIsNone(source_day(s))
        self.assertEqual(title_day('2001/920/EC: Council Decision of 4 December 2001 on the conclusion of'), ['2001-12-04'])
        self.assertEqual(title_day('COUNCIL DECISION'), [])

    def test_without_a_document_date_only_the_placeholder_rule_applies(self):
        self.assertEqual(source_day(src(['1002-02-02', '1980-03-01'], [])), '1980-03-01')


class Target(unittest.TestCase):
    def test_source_before_the_cited_act_is_undetermined(self):
        t = {**TARGET, 'end_of_validity': ['2020-06-30'], 'document': ['2018-01-12']}
        res, case, ended, why = decide({}, t, src(['2002-03-02'], ['2002-02-01']), None)
        self.assertEqual((res, case, ended), ('undetermined', 'source_before_target', ''))
        self.assertIn('2018-01-12', why)

    def test_several_ends_are_undetermined_even_when_they_agree(self):
        t = {**TARGET, 'end_of_validity': ['2004-12-31', '2005-06-30']}
        res, case, ended, why = decide({}, t, src(['2009-12-23']), True)
        self.assertEqual((res, case, ended), ('undetermined', 'several_ends_stated', ''))
        self.assertNotIn('latest', why)

    def test_in_force_on_d_needs_no_source_day(self):
        t = {**TARGET, 'end_of_validity': ['2027-12-31', '9999-12-31']}
        self.assertEqual(decide({}, t, src(['1002-02-02']), True)[:2], ('resolved', 'act_level'))

    def test_one_end(self):
        res, case, ended, why = decide({}, TARGET, src(['2009-12-23']), True)
        self.assertEqual((res, case, ended), ('resolved_at_other_date', 'ended_before_source', '2005-07-01'))
        self.assertNotIn('latest', why)


class Reading(unittest.TestCase):
    READ = ('32013R1307', 'Articles 72(2) and 74', ('Regulation (EC) No 73/2009 is repealed.', 'It shall apply from 1 January 2015.'),
            '2015-01-01')

    def test_a_reading_overrides_a_single_stated_end(self):
        t = {**TARGET, 'end_of_validity': ['2013-12-31']}
        got = apply_reading(self.READ, *decide({}, t, src(['2014-06-01']), True), '2014-06-01', lambda q: True)
        res, case, ended, basis, why = got
        self.assertEqual((res, case, ended, basis), ('resolved_at_other_date', 'ended_after_source', '2015-01-01', 'reading'))
        self.assertIn('2013-12-31', why)
        self.assertIn("'It shall apply from 1 January 2015.'", why)

    def test_a_reading_that_agrees_keeps_the_mechanical_basis(self):
        t = {**TARGET, 'end_of_validity': ['2014-12-31']}
        res, case, ended, basis, why = apply_reading(self.READ, *decide({}, t, src(['2014-06-01']), True), '2014-06-01',
                                                     lambda q: True)
        self.assertEqual((res, case, ended, basis), ('resolved_at_other_date', 'ended_after_source', '2015-01-01', 'mechanical'))
        self.assertIn('agrees', why)

    def test_a_reading_settles_several_ends(self):
        t = {**TARGET, 'end_of_validity': ['2013-12-31', '2016-06-30']}
        res, case, ended, basis, why = apply_reading(self.READ, *decide({}, t, src(['2015-06-01']), True), '2015-06-01',
                                                     lambda q: True)
        self.assertEqual((res, case, ended, basis), ('resolved_at_other_date', 'ended_before_source', '2015-01-01', 'reading'))
        self.assertNotIn('no reading', why)

    def test_no_reading_without_its_words_or_without_s(self):
        t = {**TARGET, 'end_of_validity': ['2013-12-31']}
        mech = decide({}, t, src(['2014-06-01']), True)
        self.assertEqual(apply_reading(self.READ, *mech, '2014-06-01', lambda q: 'repealed' in q), (*mech[:3], 'mechanical', mech[3]))
        unknown = decide({}, t, src(['1002-02-02']), True)
        self.assertEqual(apply_reading(self.READ, *unknown, None, lambda q: True)[:4], (*unknown[:3], 'mechanical'))


if __name__ == '__main__':
    unittest.main()
