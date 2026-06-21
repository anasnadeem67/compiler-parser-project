"""
ll1_table.py
-------------
Builds the LL(1) predictive parsing table from FIRST/FOLLOW sets,
and detects FIRST/FIRST and FIRST/FOLLOW conflicts.
"""

from typing import Dict, List, Set, Tuple

from grammar.grammar_reader import Grammar, EPSILON, END_MARKER
from grammar.first_follow import first_of_sequence


def build_ll1_table(
    grammar: Grammar,
    first: Dict[str, Set[str]],
    follow: Dict[str, Set[str]],
):
    """
    Build the LL(1) parsing table.

    Returns:
        table: Dict[(non_terminal, terminal)] -> (lhs, rhs) production
        conflicts: List[str] human readable conflict descriptions
    """
    table: Dict[Tuple[str, str], Tuple[str, Tuple[str, ...]]] = {}
    conflicts: List[str] = []

    for nt in grammar.non_terminals:
        for rhs in grammar.productions[nt]:
            rhs_first = first_of_sequence(rhs, first, grammar)

            for term in rhs_first - {EPSILON}:
                key = (nt, term)
                if key in table and table[key] != (nt, rhs):
                    conflicts.append(
                        f"FIRST/FIRST conflict at ({nt}, {term}): both "
                        f"'{grammar.production_string(*table[key])}' and "
                        f"'{grammar.production_string(nt, rhs)}' apply."
                    )
                else:
                    table[key] = (nt, rhs)

            if EPSILON in rhs_first:
                for term in follow[nt]:
                    key = (nt, term)
                    if key in table and table[key] != (nt, rhs):
                        conflicts.append(
                            f"FIRST/FOLLOW conflict at ({nt}, {term}): both "
                            f"'{grammar.production_string(*table[key])}' and "
                            f"'{grammar.production_string(nt, rhs)}' apply."
                        )
                    else:
                        table[key] = (nt, rhs)

    return table, conflicts


def table_to_rows(grammar: Grammar, table: Dict[Tuple[str, str], Tuple[str, Tuple[str, ...]]]):
    """Convert the table dict into a list-of-dicts structure for display
    (e.g. in a Streamlit dataframe), one row per non-terminal."""
    columns = grammar.terminals + [END_MARKER]
    rows = []
    for nt in grammar.non_terminals:
        row = {"Non-Terminal": nt}
        for term in columns:
            entry = table.get((nt, term))
            row[term] = grammar.production_string(*entry) if entry else ""
        rows.append(row)
    return rows, columns
