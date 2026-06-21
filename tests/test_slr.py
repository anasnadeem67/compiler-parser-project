"""
test_slr.py
------------
Unit tests for the SLR(1) parser. Confirms that SLR(1) resolves the
shift-reduce conflicts that pure LR(0) has on a left-recursive
expression grammar, and correctly accepts/rejects strings.
"""

import unittest

from grammar.grammar_reader import parse_grammar
from parsers.slr1_parser import build_slr_parser, parse_slr1

GRAMMAR_TEXT = """
E -> E + T | T
T -> T * F | F
F -> ( E ) | id
"""


class TestSLR1(unittest.TestCase):
    def setUp(self):
        self.grammar = parse_grammar(GRAMMAR_TEXT)
        (self.states, self.transitions, self.augmented, self.aug_start,
         self.action, self.goto, self.conflicts, self.first, self.follow) = build_slr_parser(self.grammar)

    def test_no_conflicts(self):
        self.assertEqual(self.conflicts, [])

    def test_valid_strings_accepted(self):
        for s in ["id + id * id", "( id + id )", "id + id + id", "id"]:
            result = parse_slr1(self.grammar, self.action, self.goto, s)
            self.assertTrue(result.accepted, f"Expected '{s}' to be accepted")

    def test_invalid_strings_rejected(self):
        for s in ["id +", "( ( id", "+ id", "id id"]:
            result = parse_slr1(self.grammar, self.action, self.goto, s)
            self.assertFalse(result.accepted, f"Expected '{s}' to be rejected")


if __name__ == "__main__":
    unittest.main()
