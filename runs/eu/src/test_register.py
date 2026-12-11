"""python3 -I -B runs/eu/src/test_register.py"""
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from register_pilot import decide, source_day  # noqa: E402

TARGET = {'known': True, 'in_force': ['0'], 'end_of_validity': ['2005-06-30']}


class Placeholder(unittest.TestCase):
    def test_placeholder_is_no_entry_into_force(self):
        res, case, ended, why = decide({}, TARGET, {'entry_into_force': ['1001-01-01', '2009-12-23']}, True)
        self.assertEqual((res, case, ended), ('resolved_at_other_date', 'ended_before_source', '2005-07-01'))
        self.assertIn('S is 2009-12-23', why)

    def test_only_the_placeholder_leaves_s_unknown(self):
        res, case, ended, why = decide({}, TARGET, {'entry_into_force': ['1001-01-01']}, True)
        self.assertEqual((res, case), ('undetermined', 'source_date_unknown'))
        self.assertIn('1001-01-01', why)

    def test_source_day(self):
        self.assertEqual(source_day({'entry_into_force': ['1001-01-01', '2010-01-01', '2009-12-23']}), '2009-12-23')
        self.assertIsNone(source_day({'entry_into_force': ['1001-01-01']}))


if __name__ == '__main__':
    unittest.main()
