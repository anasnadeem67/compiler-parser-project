"""
clr1_parser.py
---------------
Implements Canonical LR(1) parsing: builds the LR(1) item-set automaton
(with explicit lookaheads), constructs the CLR(1) ACTION/GOTO table, and
drives parsing using the shared shift-reduce engine.

Independent of Streamlit.
"""

from grammar.grammar_reader import Grammar
from automata.clr_automata import build_lr1_automaton
from tables.clr_table import build_clr_table
from parsers.lr0_parser import run_shift_reduce_parser, LRResult  # noqa: F401


def build_clr_parser(grammar: Grammar):
    """
    Construct everything needed for CLR(1) parsing.

    Returns:
        states, transitions, augmented, aug_start, action, goto, conflicts
    """
    states, transitions, augmented, aug_start, first = build_lr1_automaton(grammar)
    action, goto, conflicts = build_clr_table(states, transitions, augmented, aug_start)
    return states, transitions, augmented, aug_start, action, goto, conflicts


def parse_clr1(grammar: Grammar, action, goto, input_string: str) -> LRResult:
    return run_shift_reduce_parser(grammar, action, goto, input_string)
