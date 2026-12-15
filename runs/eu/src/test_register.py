"""python3 -I -B runs/eu/src/test_register.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from register_pilot import READINGS, apply_clause, apply_note, apply_reading, clause_note, decide, source_day, title_day  # noqa: E402
from register_run import clause_entry  # noqa: E402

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

    def test_an_end_before_the_cited_act_is_no_end(self):
        t = {**TARGET, 'end_of_validity': ['1987-12-31'], 'document': ['1988-07-18']}
        res, case, ended, why = decide({}, t, src(['1998-01-01']), True)
        self.assertEqual((res, case, ended), ('undetermined', 'end_before_target', ''))
        self.assertIn('1988-07-18', why)

    def test_one_end(self):
        res, case, ended, why = decide({}, TARGET, src(['2009-12-23']), True)
        self.assertEqual((res, case, ended), ('resolved_at_other_date', 'ended_before_source', '2005-07-01'))
        self.assertNotIn('latest', why)


class Reading(unittest.TestCase):
    READ = {'act': '32013R1307', 'end': '2015-01-01',
            'parts': [{'article': 'Article 72(2)', 'words': 'Regulation (EC) No 73/2009 is repealed.'},
                      {'article': 'Article 74', 'words': 'It shall apply from 1 January 2015.'}]}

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

    def test_a_stated_end_that_is_the_repeal_day_moves_one_day_earlier(self):
        t = {**TARGET, 'end_of_validity': ['2013-07-11']}
        read = {'act': '32009R1223', 'end': '2013-07-11',
                'parts': [{'article': 'Article 38', 'words': 'Directive 76/768/EEC is repealed with effect from 11 July 2013'}]}
        mech = decide({}, t, src(['2010-01-01']), True)
        self.assertEqual(mech[2], '2013-07-12')
        res, case, ended, basis, why = apply_reading(read, *mech, '2010-01-01', lambda q: True)
        self.assertEqual((ended, basis), ('2013-07-11', 'reading'))
        self.assertIn('not on 2013-07-12', why)

    def test_a_note_replaces_the_claim_that_no_reading_settles(self):
        t = {**TARGET, 'end_of_validity': ['2013-12-31', '2016-06-30']}
        note = {'act': '32013R1308', 'note': 'listed provisions keep applying, so no one day ends the whole act',
                'parts': [{'article': 'Article 230(1)', 'words': 'Regulation (EC) No 1234/2007 is repealed.'}]}
        mech = decide({}, t, src(['2015-06-01']), True)
        res, case, ended, basis, got = apply_note(note, *mech, lambda q: True)
        self.assertEqual((res, case, ended, basis), (*mech[:3], 'mechanical'))
        self.assertNotIn('no reading', got)
        self.assertIn("Article 230(1) of 32013R1308 reads 'Regulation (EC) No 1234/2007 is repealed.'", got)
        self.assertTrue(got.endswith('Listed provisions keep applying, so no one day ends the whole act.'))
        self.assertEqual(apply_note(note, *mech, lambda q: False), (*mech[:3], 'mechanical', mech[3]))

    def test_a_note_takes_away_a_single_stated_end(self):
        t = {**TARGET, 'end_of_validity': ['2010-08-31']}
        note = {'act': '32003R1831', 'note': "the register's end is that of Article 16 only",
                'parts': [{'article': 'Article 25', 'words': 'Directive 70/524/EEC is repealed.'}]}
        res, case, ended, basis, why = apply_note(note, *decide({}, t, src(['2004-01-01'], ['2003-11-01']), True), lambda q: True)
        self.assertEqual((res, case, ended, basis), ('undetermined', 'end_disowned_by_reading', '', 'reading'))
        self.assertIn('2010-08-31', why)
        self.assertIn("The register's end is that of Article 16 only", why)
        kept = apply_note({**note, 'register_end_stands': True}, *decide({}, t, src(['2004-01-01'], ['2003-11-01']), True), lambda q: True)
        self.assertEqual(kept[:4], ('resolved_at_other_date', 'ended_after_source', '2010-09-01', 'mechanical'))


class Clause(unittest.TestCase):
    def entry(self, target, words, eov, art='Article 9'):
        return clause_entry(target, '32010R1095', art, words, eov)

    def test_a_clause_date_after_the_stated_end_is_the_end(self):
        got = self.entry('32009D0077', 'Commission Decision 2009/77/EC, establishing CESR, is hereby repealed with effect from 1 January 2011.',
                         ['2010-12-15'], 'Article 77; clause in Article 76')
        self.assertEqual(got, {'act': '32010R1095', 'end': '2011-01-01', 'found_by': 'program', 'parts': [
            {'article': 'Article 77', 'words': 'Commission Decision 2009/77/EC, establishing CESR, is hereby repealed with effect from 1 January 2011.'}]})

    def test_a_clause_that_names_the_stated_end_moves_it_one_day_earlier(self):
        got = self.entry('31997L0007', 'Directives 97/7/EC and 2005/29/EC are repealed as of 13 June 2014.', ['2014-06-13'])
        self.assertEqual(got['end'], '2014-06-13')

    def test_no_entry_where_the_clause_agrees_or_names_no_day(self):
        self.assertIsNone(self.entry('31997L0007', 'Directive 97/7/EC is repealed as of 13 June 2014.', ['2014-06-12']))
        self.assertIsNone(self.entry('31997L0007', 'Directive 97/7/EC is hereby repealed.', ['2014-06-12']))

    def test_no_entry_where_the_dated_sentence_repeals_other_acts(self):
        self.assertIsNone(self.entry('31971L0118', 'Directives 85/358/EEC and 86/469/EEC and Decisions 89/187/EEC and 91/664/EEC '
                                     'are hereby repealed as from 1 July 1997. ... (a) Article 4 (3) of Directive 71/118/EEC;', ['2005-12-31']))

    def test_no_entry_for_several_ends_or_an_act_named_only_as_amending(self):
        self.assertIsNone(self.entry('31997L0007', 'Directive 97/7/EC is repealed as of 13 June 2014.', ['2014-06-13', '2015-01-01']))
        self.assertIsNone(self.entry('32002L0065', 'Directive 97/7/EC, as amended by Directive 2002/65/EC of the European '
                                     'Parliament and of the Council of 23 September 2002, is repealed as of 13 June 2014.', ['2014-06-13']))

    def test_an_earlier_day_or_several_days_leave_the_register_end_and_say_so(self):
        earlier = self.entry('31990L0385', 'Directives 90/385/EEC and 93/42/EEC are repealed with effect from 26 May 2020.', ['2021-05-25'])
        self.assertEqual((earlier['days'], earlier['register_end_stands'], 'end' in earlier), (['2020-05-26'], True, False))
        two = self.entry('31999R1257', 'Regulation (EC) No 1257/1999 shall be repealed with effect from 1 January 2007 with the exception '
                         'of Article 15. These provisions shall be repealed with effect from 1 January 2010.', ['2009-12-31'])
        self.assertEqual(two['days'], ['2007-01-01', '2010-01-01'])
        t = {**TARGET, 'end_of_validity': ['2021-05-25']}
        res, case, ended, basis, why = apply_clause(earlier, *decide({}, t, src(['2010-01-01']), True), '2010-01-01', lambda q: True)
        self.assertEqual((ended, basis), ('2021-05-26', 'mechanical'))
        self.assertIn('names 2020-05-26, not 2021-05-26', why)
        self.assertIn('names 2007-01-01 and 2010-01-01; the end here is the register\'s, 2010-01-01', clause_note(two['days'], '2010-01-01'))

    def test_a_clause_found_by_a_program_keeps_the_mechanical_basis(self):
        read = self.entry('31997L0007', 'Directive 97/7/EC is repealed as of 13 June 2014.', ['2014-06-13'])
        t = {**TARGET, 'end_of_validity': ['2014-06-13']}
        res, case, ended, basis, why = apply_reading(read, *decide({}, t, src(['2010-01-01']), True), '2010-01-01', lambda q: True)
        self.assertEqual((ended, basis), ('2014-06-13', 'mechanical'))
        self.assertIn('a program found', why)
        self.assertNotIn('Reading:', why)


class ReadingsFile(unittest.TestCase):
    def test_every_reading_names_an_act_quotes_its_words_and_gives_an_end_or_a_note(self):
        for kind, key in (('ends', 'end'), ('notes', 'note')):
            for target, r in READINGS[kind].items():
                self.assertRegex(target, r'^[0-9]{5}[A-Z][0-9]{4}$')
                self.assertRegex(r['act'], r'^[0-9]{5}[A-Z][0-9]{4}$')
                self.assertTrue(r['parts'] and all(p['article'] and p['words'] for p in r['parts']), target)
                self.assertTrue(r[key], target)
        self.assertFalse(set(READINGS['ends']) & set(READINGS['notes']))


if __name__ == '__main__':
    unittest.main()
