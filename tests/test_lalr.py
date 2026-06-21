"""
test_lalr.py
-------------
Unit tests for the LALR(1) parser. Confirms state merging works (LALR
state count == LR(0)/SLR(1) state count, and strictly less than CLR(1)),
and that the classic LALR(1)-but-not-SLR(1) grammar parses correctly
with no conflicts.
"""

import unittest

from grammar.grammar_reader import parse_grammar
from parsers.lalr1_parser import build_lalr_parser, parse_lalr1
from parsers.slr1_parser import build_slr_parser
from parsers.clr1_parser import build_clr_parser

GRAMMAR_TEXT = """
E -> E + T | T
T -> T * F | F
F -> ( E ) | id
"""

# Classic Aho-Ullman example: LALR(1) but NOT SLR(1)
LALR_NOT_SLR_GRAMMAR = """
S -> L = R | R
L -> * R | id
R -> L
"""


class TestLALR1(unittest.TestCase):
    def setUp(self):
        self.grammar = parse_grammar(GRAMMAR_TEXT)
        (self.states, self.transitions, self.augmented, self.aug_start,
         self.action, self.goto, self.conflicts, self.merge_map) = build_lalr_parser(self.grammar)

    def test_no_conflicts_on_expression_grammar(self):
        self.assertEqual(self.conflicts, [])

    def test_state_count_matches_slr(self):
        slr_states, *_rest = build_slr_parser(self.grammar)
        self.assertEqual(len(self.states), len(slr_states))

    def test_state_count_less_than_clr(self):
        clr_states, *_rest = build_clr_parser(self.grammar)
        self.assertLess(len(self.states), len(clr_states))

    def test_valid_strings_accepted(self):
        for s in ["id + id * id", "( id + id )", "id + id + id"]:
            result = parse_lalr1(self.grammar, self.action, self.goto, s)
            self.assertTrue(result.accepted, f"Expected '{s}' to be accepted")

    def test_invalid_strings_rejected(self):
        for s in ["id +", "( ( id"]:
            result = parse_lalr1(self.grammar, self.action, self.goto, s)
            self.assertFalse(result.accepted, f"Expected '{s}' to be rejected")

    def test_lalr_resolves_slr_conflict(self):
        slr_grammar = parse_grammar(LALR_NOT_SLR_GRAMMAR)
        slr_states, slr_t, slr_aug, slr_aug_s, slr_action, slr_goto, slr_conflicts, sf, sfo = build_slr_parser(slr_grammar)
        self.assertGreater(len(slr_conflicts), 0, "SLR(1) should have a conflict on this grammar")

        lalr_grammar = parse_grammar(LALR_NOT_SLR_GRAMMAR)
        states, t, aug, aug_s, action, goto, conflicts, merge_map = build_lalr_parser(lalr_grammar)
        self.assertEqual(conflicts, [], "LALR(1) should have NO conflict on this grammar")

        result = parse_lalr1(lalr_grammar, action, goto, "* id = id")
        self.assertTrue(result.accepted)


if __name__ == "__main__":
    unittest.main()
