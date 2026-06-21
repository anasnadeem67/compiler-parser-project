"""
test_ll1.py
------------
Unit tests for the LL(1) predictive parser (grammar, FIRST/FOLLOW,
table construction, and string parsing).

Run with: python -m pytest tests/test_ll1.py -v
       or: python -m unittest tests.test_ll1
"""

import unittest

from grammar.grammar_reader import parse_grammar
from grammar.first_follow import compute_first_sets, compute_follow_sets, format_set
from parsers.ll1_parser import build_ll1_parser, parse_ll1

GRAMMAR_TEXT = """
E -> T X
X -> + T X | e
T -> F Y
Y -> * F Y | e
F -> ( E ) | id
"""


class TestLL1(unittest.TestCase):
    def setUp(self):
        self.grammar = parse_grammar(GRAMMAR_TEXT)

    def test_first_sets(self):
        first = compute_first_sets(self.grammar)
        self.assertEqual(first["F"], {"(", "id"})
        self.assertEqual(first["T"], {"(", "id"})
        self.assertEqual(first["E"], {"(", "id"})

    def test_follow_sets(self):
        first = compute_first_sets(self.grammar)
        follow = compute_follow_sets(self.grammar, first)
        self.assertEqual(follow["E"], {"$", ")"})
        self.assertEqual(follow["T"], {"$", ")", "+"})
        self.assertEqual(follow["F"], {"$", ")", "+", "*"})

    def test_no_conflicts(self):
        _first, _follow, _table, conflicts = build_ll1_parser(self.grammar)
        self.assertEqual(conflicts, [])

    def test_valid_strings_accepted(self):
        _first, _follow, table, _conflicts = build_ll1_parser(self.grammar)
        for s in ["id + id", "id * id", "( id + id )", "id"]:
            result = parse_ll1(self.grammar, table, s)
            self.assertTrue(result.accepted, f"Expected '{s}' to be accepted")

    def test_invalid_strings_rejected(self):
        _first, _follow, table, _conflicts = build_ll1_parser(self.grammar)
        for s in ["+ id", "id *", "( ( id", "id id"]:
            result = parse_ll1(self.grammar, table, s)
            self.assertFalse(result.accepted, f"Expected '{s}' to be rejected")


if __name__ == "__main__":
    unittest.main()
