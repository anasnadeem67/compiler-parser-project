"""
clr_table.py
-------------
Builds the ACTION / GOTO table for a Canonical LR(1) parser. Reduce
actions use the lookahead carried by each LR(1) item directly (no need
to fall back on FOLLOW sets), which is why CLR(1) is the most powerful
(and most memory-hungry) of the LR family.
"""

from typing import Dict, List, Tuple

from grammar.grammar_reader import Grammar, END_MARKER
from automata.clr_automata import State1
from tables.lr0_table import _set_action


def build_clr_table(
    states: List[State1],
    transitions: Dict[Tuple[int, str], int],
    augmented: Grammar,
    aug_start: str,
):
    action: Dict[Tuple[int, str], tuple] = {}
    goto: Dict[Tuple[int, str], int] = {}
    conflicts: List[str] = []

    for i, state in enumerate(states):
        for (lhs, rhs, dot, la) in state:
            if dot < len(rhs):
                sym = rhs[dot]
                if augmented.is_terminal(sym):
                    target = transitions.get((i, sym))
                    if target is not None:
                        key = (i, sym)
                        new_action = ("shift", target)
                        _set_action(action, key, new_action, conflicts, augmented)
            else:
                if lhs == aug_start and la == END_MARKER:
                    key = (i, END_MARKER)
                    _set_action(action, key, ("accept",), conflicts, augmented)
                elif lhs != aug_start:
                    key = (i, la)
                    new_action = ("reduce", lhs, rhs)
                    _set_action(action, key, new_action, conflicts, augmented)

        for nt in augmented.non_terminals:
            target = transitions.get((i, nt))
            if target is not None:
                goto[(i, nt)] = target

    return action, goto, conflicts
