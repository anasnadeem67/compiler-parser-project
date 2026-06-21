"""
clr_automata.py
-----------------
Builds the canonical collection of LR(1) item sets for a grammar.

An LR(1) item is a tuple: (lhs, rhs, dot, lookahead)
    lhs: str                 -- left-hand side non-terminal
    rhs: Tuple[str, ...]     -- right-hand side symbols
    dot: int                 -- position of the dot in rhs
    lookahead: str           -- single terminal lookahead symbol
"""

from typing import Dict, FrozenSet, List, Set, Tuple

from grammar.grammar_reader import Grammar, augment_grammar, EPSILON
from grammar.first_follow import first_of_sequence

Item1 = Tuple[str, Tuple[str, ...], int, str]
State1 = FrozenSet[Item1]


def item1_to_string(item: Item1) -> str:
    lhs, rhs, dot, la = item
    symbols = list(rhs)
    symbols.insert(dot, "•")
    rhs_str = " ".join(symbols) if symbols != ["•"] else "•"
    return f"{lhs} -> {rhs_str}, {la}"


def closure_lr1(items: Set[Item1], grammar: Grammar, first: Dict[str, Set[str]]) -> State1:
    closure_set: Set[Item1] = set(items)
    changed = True
    while changed:
        changed = False
        for (lhs, rhs, dot, la) in list(closure_set):
            if dot < len(rhs):
                sym = rhs[dot]
                if grammar.is_non_terminal(sym):
                    beta = rhs[dot + 1:]
                    lookahead_seq = beta + (la,)
                    beta_first = first_of_sequence(lookahead_seq, first, grammar)
                    lookaheads = beta_first - {EPSILON}
                    for prod_rhs in grammar.productions.get(sym, []):
                        for lk in lookaheads:
                            new_item = (sym, prod_rhs, 0, lk)
                            if new_item not in closure_set:
                                closure_set.add(new_item)
                                changed = True
    return frozenset(closure_set)


def goto_lr1(state: State1, symbol: str, grammar: Grammar, first: Dict[str, Set[str]]) -> State1:
    moved: Set[Item1] = set()
    for (lhs, rhs, dot, la) in state:
        if dot < len(rhs) and rhs[dot] == symbol:
            moved.add((lhs, rhs, dot + 1, la))
    if not moved:
        return frozenset()
    return closure_lr1(moved, grammar, first)


def build_lr1_automaton(grammar: Grammar):
    """
    Build the canonical LR(1) collection.

    Returns:
        states: List[State1]
        transitions: Dict[(int, symbol), int]
        augmented_grammar: Grammar
        aug_start: str
        first: Dict[str, Set[str]]  -- FIRST sets used during closure
    """
    augmented, aug_start = augment_grammar(grammar)

    # FIRST sets must be computed on the augmented grammar (extra start
    # symbol production doesn't change FIRST of original non-terminals,
    # but we compute on augmented for correctness/consistency).
    from grammar.first_follow import compute_first_sets
    first = compute_first_sets(augmented)

    start_item: Item1 = (aug_start, (grammar.start_symbol,), 0, "$")
    start_state = closure_lr1({start_item}, augmented, first)

    states: List[State1] = [start_state]
    transitions: Dict[Tuple[int, str], int] = {}

    all_symbols = list(augmented.terminals) + list(grammar.non_terminals)

    changed = True
    while changed:
        changed = False
        for i in range(len(states)):
            state = states[i]
            for sym in all_symbols:
                target = goto_lr1(state, sym, augmented, first)
                if not target:
                    continue
                if target not in states:
                    states.append(target)
                    changed = True
                j = states.index(target)
                transitions[(i, sym)] = j

    return states, transitions, augmented, aug_start, first
