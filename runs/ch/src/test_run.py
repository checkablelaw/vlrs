"""python3 -I -B runs/ch/src/test_run.py makes no request: fixtures.json holds articles cut unchanged from Fedlex's XML."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run as R  # noqa: E402

FIXTURES = {(x['row'], x['article']): x['xml'] for x in json.load(open(os.path.join(HERE, 'fixtures.json'), encoding='utf-8'))}


def printed(xml, article, path=''):
    return R.printed(R.unit(xml, {'articles': [article], 'path': path}))


def item(inner):
    return ('<article eId="art_1"><num><b>Art. 1</b></num><paragraph eId="art_1/para_1"><num>1</num><content><blockList>'
            f'<item eId="art_1/para_1/bull_u1">{inner}</item><item eId="art_1/para_1/lbl_b"><num>b.</num><p>Zweites Wort.</p></item>'
            '</blockList></content></paragraph></article>')


class LetterInText(unittest.TestCase):
    def test_148_is_printed_only_after_the_repair(self):
        xml = FIXTURES['ch-lcl-148', '6']
        self.assertFalse(printed(xml, '6', '2/a'))
        self.assertTrue(printed(R.repair(xml), '6', '2/a'))
        self.assertTrue(printed(R.repair(xml), '6', '2/d'))

    def test_148_keeps_its_neighbours(self):
        xml = FIXTURES['ch-lcl-148', '6']
        for path, there in (('2/b', True), ('2/c', True), ('2/e', False), ('1/a', False), ('3/a', False), ('2/2', False)):
            self.assertEqual(there, printed(R.repair(xml), '6', path), path)

    def test_148_letter_a_holds_its_own_words_only(self):
        words = R.plain(R.unit(R.repair(FIXTURES['ch-lcl-148', '6']), {'articles': ['6'], 'path': '2/a'}))
        self.assertIn('Milizmilitärpiloten, die in ihrer beruflichen Funktion', words)
        self.assertNotIn('Milizbordoperateure', words)

    def test_absent_letters_stay_absent(self):
        for row, article, path, neighbour in (('ch-lcl-005', '45', '1/g', '4/g'), ('ch-lcl-021', '14', 'd', '3'),
                                              ('ch-lcl-135', '14', '1/e', '2/e'), ('ch-lcl-177', '87w', 'd', '2/d')):
            xml = R.repair(FIXTURES[row, article])
            self.assertFalse(printed(xml, article, path), row)
            self.assertTrue(printed(xml, article, neighbour), row)

    def test_other_text_after_an_empty_number_is_no_letter(self):
        for text in ('<p>z. B. ein Fahrzeug</p>', '<p>a. ein Fahrzeug</p>', '<p>– ein Fahrzeug</p>', '<p>2.</p><p>ein Fahrzeug</p>'):
            xml = R.repair(item('<num/>' + text))
            for path in ('1/z', '1/a', '1/2'):
                self.assertFalse(printed(xml, '1', path), (text, path))
            self.assertTrue(printed(xml, '1', '1/b'), text)

    def test_an_empty_number_does_not_swallow_the_words_after_it(self):
        part = '<paragraph eId="x"><num/><p>Erstes Wort.</p><item><num>1.</num></item></paragraph>'
        self.assertFalse(R.printed(part))
        self.assertTrue(R.printed(R.repair(part)))


class ArticleInText(unittest.TestCase):
    def test_133_is_printed_only_after_the_repair(self):
        xml = FIXTURES['ch-lcl-133', '1']
        self.assertFalse(printed(xml, '2'))
        self.assertTrue(printed(R.repair(xml), '2'))
        self.assertTrue(printed(R.repair(xml), '2', '2'))
        self.assertFalse(printed(R.repair(xml), '2', '3'))
        self.assertFalse(printed(R.repair(xml), '3'))

    def test_133_leaves_article_1_its_own_words(self):
        words = R.plain(R.article_by_eid(R.repair(FIXTURES['ch-lcl-133', '1']), 'art_1'))
        self.assertIn('Lernbereitschaft', words)
        self.assertNotIn('dauert 3 Jahre', words)

    def test_an_article_with_its_own_element_is_not_split_off_again(self):
        xml = FIXTURES['ch-lcl-133', '1'] + '<article eId="art_2"><num>Art. 2</num></article>'
        self.assertEqual(1, R.repair(xml).count('eId="art_2"'))

    def test_a_citation_in_running_text_is_no_article(self):
        xml = item('<num>a.</num><p>nach <b>Art. 2</b> Dauer</p>')
        self.assertFalse(printed(R.repair(xml), '2'))


class NoOtherChange(unittest.TestCase):
    def test_sound_articles_come_back_byte_for_byte(self):
        for key in (('ch-lcl-005', '45'), ('ch-lcl-021', '14'), ('ch-lcl-135', '14'), ('ch-lcl-177', '87w')):
            self.assertEqual(FIXTURES[key], R.repair(FIXTURES[key]), key)


def decide(row, texts, acts, versions):
    kept = R.F.get, R.acts, R.versions, R._xml
    R.F.get, R._xml = (lambda url: {'text': texts[url], 'sha256': ''}), {}
    R.acts, R.versions = (lambda sr: ('', acts[sr])), (lambda act: ('', versions[act]))
    try:
        return R.decide(row, [])
    finally:
        R.F.get, R.acts, R.versions, R._xml = kept


class EndOfAnAct(unittest.TestCase):
    """Row 148's shape: S falls in the last version of an act that ended before D."""
    ROW = {'sr': '510.211.3', 'art_eid': 'art_5', 'site': 'SR 510.211.3 Art. 5 Abs. 3/d',
           'detail': "Cites '...' -> subdivision '2/a' does not exist in SR 512.271 Art. 6."}
    SOURCE = ('<article eId="art_5"><num>Art. 5</num><paragraph eId="art_5/para_3"><num>3</num><content><blockList>'
              '<item eId="art_5/para_3/lbl_d"><num>d.</num><p>Training nach Artikel 6 Absatz 2 Buchstabe a.</p></item>'
              '</blockList></content></paragraph></article>')
    TARGET = ('<article eId="art_6"><num>Art. 6</num><paragraph eId="art_6/para_2"><num>2</num><content><blockList>'
              '<item eId="art_6/para_2/lbl_a"><num>a.</num><p>Milizpiloten: 45 Tage;</p></item></blockList></content></paragraph></article>')

    def decide(self, target):
        texts = {'source': self.SOURCE, 'target': target}
        acts = {'510.211.3': [('citing', '2020-08-01', '')], '512.271': [('cited', '2004-01-01', '2022-07-01')]}
        versions = {'citing': [('2020-08-01', '', 'source')], 'cited': [('2011-05-01', '2022-06-30', 'target')]}
        return decide(self.ROW, texts, acts, versions)

    def test_a_unit_printed_to_the_last_ends_with_its_act(self):
        res = self.decide(self.TARGET)
        self.assertEqual(('ended_after_source', '2022-07-01', '2011-05-01'),
                         (res['case'], res['target_ended_on'], res['target_last_printed']))

    def test_a_letter_the_act_never_had_still_dangles(self):
        res = self.decide(self.TARGET.replace('<num>a.', '<num>b.'))
        self.assertEqual(('dangling', 'not_printed'), (res['result'], res['case']))


class FootnoteLink(unittest.TestCase):
    """Fedlex writes a footnote's link in two forms. Two acts are in force on S, so only the link names the second."""
    ELI = 'https://fedlex.data.admin.ch/eli/cc/'
    ROW = {'sr': '172.1', 'art_eid': 'art_1', 'site': 'SR 172.1 Art. 1', 'detail': 'Inline footnote cites SR 974.1, which is officially repealed in Fedlex.'}
    RS_URI = '<ref fedlex:rs-uri="{}" fedlex:rs="974.1" href="https://fedlex.data.admin.ch/vocabulary/legal-taxonomy/11706">SR <b>{}</b></ref>'
    HREF = '<ref href="{}">SR <b>{}</b></ref>'

    def act(self, form, linked, sr='974.1'):
        source = ('<article eId="art_1"><num>Art. 1</num><paragraph eId="art_1/para_1"><content><p>Das Bundesgesetz gilt.<authorialNote><p>'
                  + form.format(self.ELI + linked, sr) + '</p></authorialNote></p></content></paragraph></article>')
        res = decide(self.ROW, {'source': source}, {'172.1': [('citing', '2022-07-01', '')], '974.1': [
            (self.ELI + '1977/first', '1977-01-01', '2026-01-01'), (self.ELI + '2017/linked', '2017-05-01', '2025-01-01'),
            (self.ELI + '2024/later', '2024-01-01', '')]}, {'citing': [('2022-07-01', '', 'source')]})
        return res['target_act'].removeprefix(self.ELI), res['target_act_from']

    def test_both_forms_name_the_linked_act(self):
        for form in (self.RS_URI, self.HREF, self.HREF.replace('<ref ', '<ref class="x" ')):
            self.assertEqual(('2017/linked', 'footnote_link'), self.act(form, '2017/linked'), form)

    def test_a_link_to_an_act_after_s_or_under_another_number_is_not_followed(self):
        for form in (self.RS_URI, self.HREF):
            self.assertEqual(('1977/first', 'sr_number'), self.act(form, '2024/later'), form)
            self.assertEqual(('1977/first', 'sr_number'), self.act(form, '2017/linked', sr='974.10'), form)


if __name__ == '__main__':
    unittest.main()
