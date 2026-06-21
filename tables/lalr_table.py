"""
lalr_table.py
---------------
Builds the ACTION / GOTO table for an LALR(1) parser. The table
construction algorithm is identical to CLR(1) -- the only difference is
that it operates on the *merged* LALR states (states with the same core
but unioned lookaheads) produced by automata/lalr_automata.py.

Because merging states can occasionally introduce new reduce/reduce
conflicts that did not exist in the canonical LR(1) collection, this
function reuses the same conflict-aware action-setting logic as CLR(1),
so any such conflicts are still reported correctly.
"""

from typing import Dict, List, Tuple

from grammar.grammar_reader import Grammar
from automata.clr_automata import State1
from tables.clr_table import build_clr_table


def build_lalr_table(
    states: List[State1],
    transitions: Dict[Tuple[int, str], int],
    augmented: Grammar,
    aug_start: str,
):
    """
    Returns:
        action: Dict[(state, terminal)] -> action tuple
        goto:   Dict[(state, non_terminal)] -> target_state
        conflicts: List[str]
    """
    # The merged LALR states have exactly the same shape as canonical
    # LR(1) states ((lhs, rhs, dot, lookahead) items), so the CLR table
    # builder can be reused directly.
    return build_clr_table(states, transitions, augmented, aug_start)
