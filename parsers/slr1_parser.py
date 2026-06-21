"""
slr1_parser.py
---------------
Implements SLR(1) parsing: builds the LR(0) item-set automaton, then
constructs an SLR(1) ACTION/GOTO table using FOLLOW sets, and finally
drives parsing using the shared shift-reduce engine.

Independent of Streamlit.
"""

from grammar.grammar_reader import Grammar
from grammar.first_follow import compute_first_sets, compute_follow_sets
from automata.slr_automata import build_slr_automaton
from tables.slr_table import build_slr_table
from parsers.lr0_parser import run_shift_reduce_parser, LRResult  # noqa: F401


def build_slr_parser(grammar: Grammar):
    """
    Construct everything needed for SLR(1) parsing.

    Returns:
        states, transitions, augmented, aug_start, action, goto, conflicts, first, follow
    """
    states, transitions, augmented, aug_start = build_slr_automaton(grammar)
    first = compute_first_sets(grammar)
    follow = compute_follow_sets(grammar, first)
    action, goto, conflicts = build_slr_table(states, transitions, augmented, aug_start, follow)
    return states, transitions, augmented, aug_start, action, goto, conflicts, first, follow


def parse_slr1(grammar: Grammar, action, goto, input_string: str) -> LRResult:
    return run_shift_reduce_parser(grammar, action, goto, input_string)
