"""
lr0_table.py
-------------
Builds the ACTION / GOTO table for a pure LR(0) parser from the
canonical collection of LR(0) item sets.

In LR(0), a reduce action in a state applies regardless of the next
input symbol (no lookahead is used), which is the primary source of
conflicts in real grammars -- this module detects and reports them.
"""

from typing import Dict, List, Tuple

from grammar.grammar_reader import Grammar, END_MARKER
from automata.lr0_automata import State


def build_lr0_table(
    states: List[State],
    transitions: Dict[Tuple[int, str], int],
    augmented: Grammar,
    aug_start: str,
):
    """
    Returns:
        action: Dict[(state, terminal)] -> action tuple
                 ('shift', target_state) | ('reduce', lhs, rhs) | ('accept',)
        goto:   Dict[(state, non_terminal)] -> target_state
        conflicts: List[str]
    """
    action: Dict[Tuple[int, str], tuple] = {}
    goto: Dict[Tuple[int, str], int] = {}
    conflicts: List[str] = []

    all_terminals = list(augmented.terminals) + [END_MARKER]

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
                # Reduce item: dot at end of production
                if lhs == aug_start:
                    key = (i, END_MARKER)
                    _set_action(action, key, ("accept",), conflicts, augmented)
                else:
                    # Pure LR(0): reduce regardless of lookahead -> all terminals + $
                    for term in all_terminals:
                        key = (i, term)
                        new_action = ("reduce", lhs, rhs)
                        _set_action(action, key, new_action, conflicts, augmented)

        for nt in augmented.non_terminals:
            target = transitions.get((i, nt))
            if target is not None:
                goto[(i, nt)] = target

    return action, goto, conflicts


def _set_action(action, key, new_action, conflicts, grammar):
    if key in action and action[key] != new_action:
        existing = action[key]
        conflicts.append(
            f"Conflict in state {key[0]} on symbol '{key[1]}': "
            f"{_describe(existing)} vs {_describe(new_action)}."
        )
        # Keep the first action found (typically shift wins by convention)
        return
    action[key] = new_action


def _describe(act) -> str:
    if act[0] == "shift":
        return f"shift to state {act[1]}"
    if act[0] == "reduce":
        rhs_str = " ".join(act[2]) if act[2] else "ε"
        return f"reduce by {act[1]} -> {rhs_str}"
    if act[0] == "accept":
        return "accept"
    return str(act)
