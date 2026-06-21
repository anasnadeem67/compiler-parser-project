"""
slr_table.py
-------------
Builds the ACTION / GOTO table for an SLR(1) parser. Identical to LR(0)
table construction except that reduce actions for a production A -> a
are only placed in columns corresponding to terminals in FOLLOW(A),
instead of every terminal. This eliminates many of the conflicts that
plague pure LR(0) parsing.
"""

from typing import Dict, List, Set, Tuple

from grammar.grammar_reader import Grammar, END_MARKER
from automata.lr0_automata import State
from tables.lr0_table import _set_action


def build_slr_table(
    states: List[State],
    transitions: Dict[Tuple[int, str], int],
    augmented: Grammar,
    aug_start: str,
    follow: Dict[str, Set[str]],
):
    """
    Returns:
        action: Dict[(state, terminal)] -> action tuple
        goto:   Dict[(state, non_terminal)] -> target_state
        conflicts: List[str]
    """
    action: Dict[Tuple[int, str], tuple] = {}
    goto: Dict[Tuple[int, str], int] = {}
    conflicts: List[str] = []

    for i, state in enumerate(states):
        for (lhs, rhs, dot) in state:
            if dot < len(rhs):
                sym = rhs[dot]
                if augmented.is_terminal(sym):
                    target = transitions.get((i, sym))
                    if target is not None:
                        key = (i, sym)
                        new_action = ("shift", target)
                        _set_action(action, key, new_action, conflicts, augmented)
            else:
                if lhs == aug_start:
                    key = (i, END_MARKER)
                    _set_action(action, key, ("accept",), conflicts, augmented)
                else:
                    # SLR(1): reduce only on terminals in FOLLOW(lhs)
                    for term in follow.get(lhs, set()):
                        key = (i, term)
                        new_action = ("reduce", lhs, rhs)
                        _set_action(action, key, new_action, conflicts, augmented)

        for nt in augmented.non_terminals:
            target = transitions.get((i, nt))
            if target is not None:
                goto[(i, nt)] = target

    return action, goto, conflicts
