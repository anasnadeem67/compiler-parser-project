"""
test_lr0.py
------------
Unit tests for the LR(0) parser (automaton construction, table, and the
shift-reduce driver). Uses a left-recursive expression grammar that is
known NOT to be LR(0) to confirm conflicts are correctly detected.
"""

import unittest

from grammar.grammar_reader import parse_grammar
from parsers.lr0_parser import build_lr0_parser, parse_lr0

LEFT_RECURSIVE_GRAMMAR = """
E -> E + T | T
T -> T * F | F
F -> ( E ) | id
"""

# A grammar that IS pure LR(0): no shift/reduce ambiguity even without lookahead
SIMPLE_LR0_GRAMMAR = """
S -> ( L ) | a
L -> L , S | S
"""


class TestLR0(unittest.TestCase):
    def test_left_recursive_grammar_has_conflicts(self):
        grammar = parse_grammar(LEFT_RECURSIVE_GRAMMAR)
        states, transitions, augmented, aug_start, action, goto, conflicts = build_lr0_parser(grammar)
        self.assertGreater(len(conflicts), 0)

    def test_automaton_state_count_positive(self):
        grammar = parse_grammar(LEFT_RECURSIVE_GRAMMAR)
        states, *_ = build_lr0_parser(grammar)
        self.assertGreater(len(states), 1)

    def test_accept_well_formed_string_in_unambiguous_path(self):
        grammar = parse_grammar(LEFT_RECURSIVE_GRAMMAR)
        states, transitions, augmented, aug_start, action, goto, conflicts = build_lr0_parser(grammar)
        # Even with conflicts on '*', a string with no '*' should be parseable
        result = parse_lr0(grammar, action, goto, "( id + id )")
        self.assertTrue(result.accepted)

    def test_reject_malformed_string(self):
        grammar = parse_grammar(LEFT_RECURSIVE_GRAMMAR)
        states, transitions, augmented, aug_start, action, goto, conflicts = build_lr0_parser(grammar)
        result = parse_lr0(grammar, action, goto, "( ( id")
        self.assertFalse(result.accepted)


if __name__ == "__main__":
    unittest.main()
