"""python3 -I -B runs/eu/src/test_register.py"""
import os
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import date_rows as F  # noqa: E402
from register_pilot import (READINGS, apply_clause, apply_note, apply_reading, clause_note, decide, read_by, reading_for,  # noqa: E402
                            source_day, title_day)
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


class ReadBy(unittest.TestCase):
    def test_a_recorded_reading_names_the_model_and_the_day(self):
        self.assertEqual(read_by('32018R1046'), {'kind': 'model', 'name': 'Claude Opus 5.5', 'on': '2026-12-13'})

    def test_an_unrecorded_reading_says_only_that_a_model_read(self):
        self.assertEqual(read_by('32008L0048'), {'kind': 'model'})

    def test_a_reading_with_read_on_names_that_day(self):
        for target in ('31985L0374', '32002R2343', '32013R1271'):
            self.assertEqual(read_by(target), {'kind': 'model', 'name': 'Claude Opus 5.5', 'on': '2026-12-23'}, target)

    def test_a_note_is_a_reading_too(self):
        self.assertEqual(read_by('31970L0524')['kind'], 'model')

    def test_no_reader_for_an_act_no_one_read(self):
        with self.assertRaises(SystemExit):
            read_by('31997L0007')


class RepealReadOn23December(unittest.TestCase):
    """The register dates of rows whose repealing act a model read on 23 December 2026, read with readings.json."""
    def row(self, target, eov, flag, eif, document):
        t = {'known': True, 'in_force': flag, 'end_of_validity': eov, 'document': [document], 'title': []}
        s = {'entry_into_force': eif, 'document': [eif[0]], 'title': []}
        return reading_for(target, *decide({}, t, s, True), source_day(s), lambda q: True)

    def test_articles_that_outlive_the_repeal_of_1271_2013_settle_no_end(self):
        for eif in (['2019-06-27', '2021-06-28'], ['2016-06-13', '2017-05-01']):
            res, case, ended, basis, why = self.row('32013R1271', ['2018-12-31', '2019-12-31'], ['0'], eif, '2013-09-30')
            self.assertEqual((res, case, ended, basis), ('undetermined', 'several_ends_stated', '', 'mechanical'), eif)
            self.assertIn('Articles 32 and 47 of that Regulation shall continue to apply until 31 December 2019', why)

    def test_articles_that_outlive_the_repeal_of_2343_2002_take_away_its_one_stated_end(self):
        res, case, ended, basis, why = self.row('32002R2343', ['2013-12-31'], ['0'], ['2009-06-10'], '2002-12-23')
        self.assertEqual((res, case, ended, basis), ('undetermined', 'end_disowned_by_reading', '', 'reading'))
        self.assertIn('paragraphs 4 and 7 of Article 27 shall continue to apply until 31 December 2015', why)

    def test_an_article_excepted_from_the_repeal_of_3975_87_takes_away_its_one_stated_end(self):
        res, case, ended, basis, _ = self.row('31987R3975', ['2004-04-30'], ['0'], ['2004-02-18'], '1987-12-14')
        self.assertEqual((res, case, ended, basis), ('undetermined', 'end_disowned_by_reading', '', 'reading'))

    def test_articles_of_90_385_repealed_later_take_away_an_end_before_the_source(self):
        res, case, ended, basis, why = self.row('31990L0385', ['2021-05-25'], ['0'], ['2023-03-20'], '1990-06-20')
        self.assertEqual((res, case, ended, basis), ('undetermined', 'end_disowned_by_reading', '', 'reading'))
        self.assertIn('point (d) of Article 123(3)', why)

    def test_two_quoted_parts_of_one_article_name_it_once(self):
        *_, why = self.row('31990L0385', ['2021-05-25'], ['0'], ['2023-03-20'], '1990-06-20')
        self.assertIn('Article 122 of 32017R0745 reads ', why)
        self.assertNotIn('122 and 122', why)

    def test_articles_of_1605_2002_kept_for_older_commitments_take_away_its_one_end(self):
        res, case, ended, basis, _ = self.row('32002R1605', ['2013-12-31'], ['0'], ['2007-11-30'], '2002-06-25')
        self.assertEqual((res, case, ended, basis), ('undetermined', 'end_disowned_by_reading', '', 'reading'))

    def test_applying_3508_92_to_earlier_calendar_years_leaves_its_one_end(self):
        res, case, ended, basis, why = self.row('31992R3508', ['2003-10-27'], ['0'], ['2000-08-14'], '1992-11-27')
        self.assertEqual((res, case, ended, basis), ('resolved_at_other_date', 'ended_after_source', '2003-10-28', 'mechanical'))
        self.assertIn("A model's reading agrees", why)

    def test_applying_390_2013_to_the_second_reference_period_leaves_its_one_end(self):
        res, case, ended, basis, why = self.row('32013R0390', ['2019-12-31'], ['0'], ['2019-02-20'], '2013-05-03')
        self.assertEqual((res, case, ended, basis), ('resolved_at_other_date', 'ended_after_source', '2020-01-01', 'mechanical'))
        self.assertIn("A model's reading agrees", why)

    def test_the_repeal_of_85_374_ends_it_on_9_december_2026(self):
        res, case, ended, basis, _ = self.row('31985L0374', ['2026-12-08', '9999-12-31'], ['1'], ['2024-08-01', '2025-02-02'],
                                              '1985-07-25')
        self.assertEqual((res, case, ended, basis), ('resolved_at_other_date', 'ended_after_source', '2026-12-09', 'reading'))


def text_of(words):
    return lambda act: ({'url': 'u', 'final_url': 'f'}, words)


class ForkReading(unittest.TestCase):
    """date_rows' wording of a reading, which the rows proposed to lean-eu-law carry."""
    def setUp(self):
        self.text = F.text

    def tearDown(self):
        F.text = self.text

    def test_the_repealing_articles_words_give_the_end(self):
        F.text = text_of('Article 279 Repeal Regulation (EU, Euratom) 2018/1046 is repealed. It shall apply from 30 September 2024.')
        res, case, ended, why, _ = F.read_end('32018R1046', '2019-01-01')
        self.assertEqual((res, case, ended), ('resolved_at_other_date', 'ended_after_source', '2024-09-30'))
        self.assertIn('CELEX:32024R2509', why)

    def test_no_reading_when_the_words_are_missing(self):
        F.text = text_of('Regulation (EU, Euratom) 2018/1046 is repealed.')
        self.assertIsNone(F.read_end('32018R1046', '2019-01-01'))

    def test_a_reading_that_overrides_prints_one_end_and_no_unsettled_claim(self):
        F.text = text_of('Article 279 Repeal Regulation (EU, Euratom) 2018/1046 is repealed. It shall apply from 30 September 2024.')
        t = {**TARGET, 'end_of_validity': ['2020-12-31', '2021-12-13', '2024-09-29']}
        _, _, _, why = decide({}, t, src(['2019-01-01']), True)
        out = F.explain(why, t, F.read_end('32018R1046', '2019-01-01'), overrides=True)
        self.assertNotRegex(out, r'no reading')
        self.assertEqual(re.findall(r'(?:act|target) ended (?:on )?(\d{4}-\d\d-\d\d)', out), ['2024-09-30'])
        self.assertIn('overrides the register', out)

    def test_a_repeal_on_the_day_cellar_gives_ends_that_day_not_the_next(self):
        F.text = text_of('Article 43 Repeal Directive 94/9/EC, as amended by the Regulations listed in Annex XI, Part A, is repealed '
                         'with effect from 20 April 2016')
        self.assertEqual(F.read_end('31994L0009', '2001-01-01')[2], '2016-04-20')

    def test_an_unsettled_reading_drops_the_unsettled_claim(self):
        F.text = text_of('Article 230 Repeals 1. Regulation (EC) No 1234/2007 is repealed. However, the following provisions of '
                         'Regulation (EC) No 1234/2007 shall continue to apply')
        t = {**TARGET, 'end_of_validity': ['2013-12-31', '2015-03-31']}
        _, _, _, why = decide({}, t, src(['2009-01-01']), True)
        out = F.explain(why, t, F.read_note('32007R1234'), overrides=False)
        self.assertNotRegex(out, r'no reading')
        self.assertIn('Reading:', out)
        self.assertIsNone(F.read_end('32007R1234', '2009-01-01'))

    def test_a_note_takes_away_a_single_stated_end(self):
        F.text = text_of(' '.join(w for _, w in F.READ_NOTES['31970L0524'][1]))
        t = {**TARGET, 'end_of_validity': ['2010-08-31']}
        mech = decide({}, t, src(['2004-01-01'], ['2003-11-01']), True)
        res, case, ended, basis, why = F.apply_note(*mech, F.read_note('31970L0524'))
        self.assertEqual((res, case, ended, basis), ('undetermined', 'end_disowned_by_reading', '', 'reading'))
        self.assertIn('2010-08-31', why)
        self.assertNotIn('ended 2010-09-01', why)
        self.assertIn('S is 2004-01-01', why)

    def test_a_note_where_the_register_end_stands_keeps_it(self):
        F.text = text_of(' '.join(w for _, w in F.READ_NOTES['31980L1266'][1]))
        t = {**TARGET, 'end_of_validity': ['2010-08-31']}
        mech = decide({}, t, src(['2004-01-01'], ['2003-11-01']), True)
        self.assertEqual(F.apply_note(*mech, F.read_note('31980L1266'))[:4], (*mech[:3], 'mechanical'))


class ForkClause(unittest.TestCase):
    def setUp(self):
        self.text = F.text

    def tearDown(self):
        F.text = self.text

    def test_a_clause_a_program_found_gives_the_end_with_basis_mechanical(self):
        F.text = text_of(f"Article 31 {F.READ_CLAUSES['31997L0007'][1][0][1]}")
        got = F.read_end('31997L0007', '2010-01-01', clause=True)
        self.assertEqual(got[2], '2014-06-13')
        self.assertIn('a program found and no model read', got[3])
        self.assertNotIn('Reading:', got[3])
        self.assertIsNone(F.read_end('31997L0007', '2010-01-01'))

    def test_a_clause_that_names_an_earlier_day_leaves_the_end_and_says_so(self):
        F.text = text_of(F.READ_CLAUSES['31987L0102'][1][0][1])
        self.assertIsNone(F.read_end('31987L0102', '2000-07-17', clause=True))
        self.assertEqual(F.clause_sentence('31987L0102', '2010-06-11'),
                         " The repeal clause names 2010-05-12, not 2010-06-11. A later act may have moved the repeal; none was "
                         "read, so the register's end stands.")

    def test_no_sentence_without_an_end_or_the_words(self):
        F.text = text_of('other text')
        self.assertEqual(F.clause_sentence('31987L0102', '2010-06-11'), '')
        F.text = text_of(F.READ_CLAUSES['31987L0102'][1][0][1])
        self.assertEqual(F.clause_sentence('31987L0102', ''), '')

    def test_an_end_before_the_celex_year_names_the_acts_own_date(self):
        t = {**TARGET, 'document': ['1971-11-08']}
        self.assertEqual(F.own_date('31972D0005', '1971-11-24', t),
                         " The cited act's number gives the year 1972, but Cellar dates the act itself 1971-11-08, so an end in "
                         "1971 is not before it.")
        self.assertEqual(F.own_date('31972D0005', '1972-01-01', t), '')


class ForkRepealer(unittest.TestCase):
    def setUp(self):
        self.meta = F.meta

    def tearDown(self):
        F.meta = self.meta

    def test_a_repealer_missing_from_the_cache_lists_no_entry_into_force(self):
        def missing(rc):
            raise RuntimeError(f'REGISTER_OFFLINE: {rc} is not in the cache')
        F.meta = missing
        self.assertEqual(F.repealer_entry('32011R0492', {}), [])

    def test_a_cached_repealer_lists_its_days(self):
        F.meta = lambda rc: {'entry_into_force': ['2011-06-16']}
        self.assertEqual(F.repealer_entry('32011R0492', {}), ['2011-06-16'])


if __name__ == '__main__':
    unittest.main()
