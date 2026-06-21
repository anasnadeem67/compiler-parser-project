"""
lalr_automata.py
------------------
Builds the LALR(1) collection of states by taking the canonical LR(1)
collection (from clr_automata) and merging states that share the same
"core" (the set of (lhs, rhs, dot) items, ignoring lookaheads).

This is the classic "LALR by merging LR(1) states" construction. It
produces the same number of states as LR(0)/SLR(1), but each state's
items carry merged lookahead sets, giving LALR(1) more power than
SLR(1) while staying far more memory-efficient than CLR(1).
"""

from typing import Dict, FrozenSet, List, Set, Tuple

from grammar.grammar_reader import Grammar
from automata.clr_automata import build_lr1_automaton, Item1, State1

Core = FrozenSet[Tuple[str, Tuple[str, ...], int]]


def item_core(item: Item1) -> Tuple[str, Tuple[str, ...], int]:
    lhs, rhs, dot, _la = item
    return (lhs, rhs, dot)


def state_core(state: State1) -> Core:
    return frozenset(item_core(it) for it in state)


def build_lalr_automaton(grammar: Grammar):
    """
    Build the LALR(1) collection by merging canonical LR(1) states with
    identical cores.

    Returns:
        merged_states: List[State1]            -- merged item sets (lookaheads unioned)
        merged_transitions: Dict[(int, sym), int]
        augmented_grammar: Grammar
        aug_start: str
        merge_map: Dict[int, int]               -- canonical LR1 state idx -> merged state idx
    """
    lr1_states, lr1_transitions, augmented, aug_start, first = build_lr1_automaton(grammar)

    core_to_merged_index: Dict[Core, int] = {}
    merged_items: List[Set[Item1]] = []
    merge_map: Dict[int, int] = {}

    for i, state in enumerate(lr1_states):
        c = state_core(state)
        if c not in core_to_merged_index:
            core_to_merged_index[c] = len(merged_items)
            merged_items.append(set(state))
        else:
            idx = core_to_merged_index[c]
            merged_items[idx] |= set(state)
        merge_map[i] = core_to_merged_index[c]

    merged_states: List[State1] = [frozenset(s) for s in merged_items]

    merged_transitions: Dict[Tuple[int, str], int] = {}
    for (i, sym), j in lr1_transitions.items():
        mi = merge_map[i]
        mj = merge_map[j]
        merged_transitions[(mi, sym)] = mj

    return merged_states, merged_transitions, augmented, aug_start, merge_map
