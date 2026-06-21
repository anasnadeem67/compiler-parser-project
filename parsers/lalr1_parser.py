"""
lalr1_parser.py
-----------------
Implements LALR(1) parsing: builds the canonical LR(1) automaton, merges
states with identical cores to form the LALR(1) collection, constructs
the ACTION/GOTO table, and drives parsing using the shared shift-reduce
engine.

Independent of Streamlit.
"""

from grammar.grammar_reader import Grammar
from automata.lalr_automata import build_lalr_automaton
from tables.lalr_table import build_lalr_table
from parsers.lr0_parser import run_shift_reduce_parser, LRResult  # noqa: F401


def build_lalr_parser(grammar: Grammar):
    """
    Construct everything needed for LALR(1) parsing.

    Returns:
        states, transitions, augmented, aug_start, action, goto, conflicts, merge_map
    """
    states, transitions, augmented, aug_start, merge_map = build_lalr_automaton(grammar)
    action, goto, conflicts = build_lalr_table(states, transitions, augmented, aug_start)
    return states, transitions, augmented, aug_start, action, goto, conflicts, merge_map


def parse_lalr1(grammar: Grammar, action, goto, input_string: str) -> LRResult:
    return run_shift_reduce_parser(grammar, action, goto, input_string)
