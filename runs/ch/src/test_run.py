"""python3 -I -B runs/ch/src/test_run.py makes no request."""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import run as R  # noqa: E402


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
        kept = R.F.get, R.acts, R.versions, R._xml
        R.F.get, R._xml = (lambda url: {'text': texts[url], 'sha256': ''}), {}
        R.acts, R.versions = (lambda sr: ('', acts[sr])), (lambda act: ('', versions[act]))
        try:
            return R.decide(self.ROW, [])
        finally:
            R.F.get, R.acts, R.versions, R._xml = kept

    def test_a_unit_printed_to_the_last_ends_with_its_act(self):
        res = self.decide(self.TARGET)
        self.assertEqual(('ended_after_source', '2022-07-01', '2011-05-01'),
                         (res['case'], res['target_ended_on'], res['target_last_printed']))

    def test_a_letter_the_act_never_had_still_dangles(self):
        res = self.decide(self.TARGET.replace('<num>a.', '<num>b.'))
        self.assertEqual(('dangling', 'not_printed'), (res['result'], res['case']))


if __name__ == '__main__':
    unittest.main()
