"""
first_follow.py
-----------------
Computes FIRST and FOLLOW sets for a Context-Free Grammar.
Pure functions, independent of any UI framework.
"""

from typing import Dict, List, Set, Tuple

from grammar.grammar_reader import Grammar, EPSILON, END_MARKER


def compute_first_sets(grammar: Grammar) -> Dict[str, Set[str]]:
    """Compute FIRST(A) for every non-terminal A in the grammar."""
    first: Dict[str, Set[str]] = {nt: set() for nt in grammar.non_terminals}

    changed = True
    while changed:
        changed = False
        for nt in grammar.non_terminals:
            for rhs in grammar.productions[nt]:
                if len(rhs) == 0:
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON)
                        changed = True
                    continue

                add_epsilon = True
                for sym in rhs:
                    if grammar.is_terminal(sym):
                        if sym not in first[nt]:
                            first[nt].add(sym)
                            changed = True
                        add_epsilon = False
                        break
                    else:
                        sym_first = first.get(sym, set())
                        non_eps = sym_first - {EPSILON}
                        if not non_eps.issubset(first[nt]):
                            first[nt] |= non_eps
                            changed = True
                        if EPSILON not in sym_first:
                            add_epsilon = False
                            break
                if add_epsilon:
                    if EPSILON not in first[nt]:
                        first[nt].add(EPSILON)
                        changed = True
    return first


def first_of_sequence(
    sequence: Tuple[str, ...], first: Dict[str, Set[str]], grammar: Grammar
) -> Set[str]:
    """
    Compute FIRST of a sequence of grammar symbols (used for lookahead
    computation in FOLLOW sets and LR(1) item closures).
    """
    if len(sequence) == 0:
        return {EPSILON}

    result: Set[str] = set()
    all_epsilon = True
    for sym in sequence:
        if grammar.is_terminal(sym) or sym == END_MARKER:
            # Treat the end-of-input marker as a terminal symbol so that
            # lookaheads such as '$' propagate correctly through LR(1)
            # item closures.
            result.add(sym)
            all_epsilon = False
            break
        else:
            sym_first = first.get(sym, set())
            result |= (sym_first - {EPSILON})
            if EPSILON not in sym_first:
                all_epsilon = False
                break
    if all_epsilon:
        result.add(EPSILON)
    return result


def compute_follow_sets(
    grammar: Grammar, first: Dict[str, Set[str]]
) -> Dict[str, Set[str]]:
    """Compute FOLLOW(A) for every non-terminal A in the grammar."""
    follow: Dict[str, Set[str]] = {nt: set() for nt in grammar.non_terminals}
    follow[grammar.start_symbol].add(END_MARKER)

    changed = True
    while changed:
        changed = False
        for nt in grammar.non_terminals:
            for rhs in grammar.productions[nt]:
                for i, sym in enumerate(rhs):
                    if not grammar.is_non_terminal(sym):
                        continue
                    beta = rhs[i + 1:]
                    beta_first = first_of_sequence(beta, first, grammar)
                    non_eps = beta_first - {EPSILON}
                    if not non_eps.issubset(follow[sym]):
                        follow[sym] |= non_eps
                        changed = True
                    if EPSILON in beta_first:
                        if not follow[nt].issubset(follow[sym]):
                            follow[sym] |= follow[nt]
                            changed = True
    return follow


def format_set(s: Set[str]) -> str:
    """Pretty-print a set of symbols in a stable, sorted order."""
    return "{ " + ", ".join(sorted(s)) + " }"
