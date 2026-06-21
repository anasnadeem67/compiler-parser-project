"""
test_clr.py
------------
Unit tests for the Canonical LR(1) parser. Confirms correct lookahead
propagation in item closures (the $ end-marker bug case), state counts,
and accept/reject behavior.
"""

import unittest

from grammar.grammar_reader import parse_grammar
from parsers.clr1_parser import build_clr_parser, parse_clr1

GRAMMAR_TEXT = """
E -> E + T | T
T -> T * F | F
F -> ( E ) | id
"""


class TestCLR1(unittest.TestCase):
    def setUp(self):
        self.grammar = parse_grammar(GRAMMAR_TEXT)
        (self.states, self.transitions, self.augmented, self.aug_start,
         self.action, self.goto, self.conflicts) = build_clr_parser(self.grammar)

    def test_no_conflicts(self):
        self.assertEqual(self.conflicts, [])

    def test_has_more_states_than_lr0(self):
        from parsers.lr0_parser import build_lr0_parser
        lr0_states, *_ = build_lr0_parser(self.grammar)
        # CLR(1) splits states by lookahead, so it should have at least
        # as many states as LR(0), and typically more.
        self.assertGreaterEqual(len(self.states), len(lr0_states))

    def test_valid_strings_accepted(self):
        for s in ["id + id * id", "( id + id )", "id + id + id"]:
            result = parse_clr1(self.grammar, self.action, self.goto, s)
            self.assertTrue(result.accepted, f"Expected '{s}' to be accepted")

    def test_invalid_strings_rejected(self):
        for s in ["id +", "( ( id", "+ id"]:
            result = parse_clr1(self.grammar, self.action, self.goto, s)
            self.assertFalse(result.accepted, f"Expected '{s}' to be rejected")

    def test_lalr_vs_slr_distinguishing_grammar(self):
        # Classic grammar that is LALR(1)/CLR(1) parseable with no
        # conflicts, but has a conflict under SLR(1).
        text = """
        S -> L = R | R
        L -> * R | id
        R -> L
        """
        grammar = parse_grammar(text)
        states, t, aug, aug_s, action, goto, conflicts = build_clr_parser(grammar)
        self.assertEqual(conflicts, [])
        result = parse_clr1(grammar, action, goto, "* id = id")
        self.assertTrue(result.accepted)


if __name__ == "__main__":
    unittest.main()
