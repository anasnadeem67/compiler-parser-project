"""
lr0_automata.py
-----------------
Builds the canonical collection of LR(0) item sets (the LR(0) DFA) for a
grammar: closure, goto, and the full set of states + transitions.

An LR(0) item is represented as a tuple: (lhs, rhs, dot)
    lhs: str                 -- left-hand side non-terminal
    rhs: Tuple[str, ...]     -- right-hand side symbols
    dot: int                 -- position of the dot in rhs (0..len(rhs))
"""

from typing import Dict, FrozenSet, List, Set, Tuple

from grammar.grammar_reader import Grammar, augment_grammar

Item = Tuple[str, Tuple[str, ...], int]
State = FrozenSet[Item]


def item_to_string(item: Item) -> str:
    lhs, rhs, dot = item
    symbols = list(rhs)
    symbols.insert(dot, "•")
    rhs_str = " ".join(symbols) if symbols != ["•"] else "•"
    return f"{lhs} -> {rhs_str}"


def closure_lr0(items: Set[Item], grammar: Grammar) -> State:
    closure_set: Set[Item] = set(items)
    changed = True
    while changed:
        changed = False
        for (lhs, rhs, dot) in list(closure_set):
            if dot < len(rhs):
                sym = rhs[dot]
                if grammar.is_non_terminal(sym):
                    for prod_rhs in grammar.productions.get(sym, []):
                        new_item = (sym, prod_rhs, 0)
                        if new_item not in closure_set:
                            closure_set.add(new_item)
                            changed = True
    return frozenset(closure_set)


def goto_lr0(state: State, symbol: str, grammar: Grammar) -> State:
    moved: Set[Item] = set()
    for (lhs, rhs, dot) in state:
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.add((lhs, rhs, dot + 1))
    if not moved:
        return frozenset()
    return closure_lr0(moved, grammar)


def build_lr0_automaton(grammar: Grammar):
    """
    Build the canonical LR(0) collection.

    Returns:
        states: List[State]                 -- list of item sets (DFA states)
        transitions: Dict[(int, symbol), int]  -- state transition table
        augmented_grammar: Grammar
        aug_start: str                       -- augmented start symbol, e.g. "E'"
    """
    augmented, aug_start = augment_grammar(grammar)
    start_item: Item = (aug_start, (grammar.start_symbol,), 0)
    start_state = closure_lr0({start_item}, augmented)

    states: List[State] = [start_state]
    transitions: Dict[Tuple[int, str], int] = {}

    all_symbols = list(augmented.terminals) + list(grammar.non_terminals)

    changed = True
    while changed:
        changed = False
        for i in range(len(states)):
            state = states[i]
            for sym in all_symbols:
                target = goto_lr0(state, sym, augmented)
                if not target:
                    continue
                if target not in states:
                    states.append(target)
                    changed = True
                j = states.index(target)
                transitions[(i, sym)] = j

    return states, transitions, augmented, aug_start
