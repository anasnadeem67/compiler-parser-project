"""
grammar_validator.py
----------------------
Validates a parsed Grammar object and reports human-readable errors
or warnings before it is used to build any parser.
"""

from typing import List

from grammar.grammar_reader import Grammar


def validate_grammar(grammar: Grammar) -> List[str]:
    """
    Validate a Grammar object.

    Returns a list of error message strings. An empty list means the
    grammar is valid and safe to use for parser construction.
    """
    errors: List[str] = []

    if not grammar.start_symbol:
        errors.append("No start symbol could be determined.")

    if not grammar.non_terminals:
        errors.append("Grammar has no non-terminals / productions.")

    # Every non-terminal must have at least one production
    for nt in grammar.non_terminals:
        if nt not in grammar.productions or len(grammar.productions[nt]) == 0:
            errors.append(f"Non-terminal '{nt}' has no productions defined.")

    # Every non-terminal referenced on a RHS must be defined
    defined = set(grammar.non_terminals)
    for nt in grammar.non_terminals:
        for rhs in grammar.productions.get(nt, []):
            for sym in rhs:
                if sym[:1].isupper() and sym not in defined and sym not in grammar.terminals:
                    # Looks like an undefined non-terminal (capitalized symbol)
                    errors.append(
                        f"Symbol '{sym}' used in production of '{nt}' is not defined "
                        f"as a non-terminal and is not a recognized terminal."
                    )

    # Detect duplicate identical productions (warning, not fatal)
    for nt in grammar.non_terminals:
        seen = set()
        for rhs in grammar.productions.get(nt, []):
            if rhs in seen:
                errors.append(
                    f"Duplicate production found for '{nt}': "
                    f"{grammar.production_string(nt, rhs)}"
                )
            seen.add(rhs)

    return errors


def is_left_recursive(grammar: Grammar) -> List[str]:
    """Return list of non-terminals that are immediately left-recursive."""
    recursive = []
    for nt in grammar.non_terminals:
        for rhs in grammar.productions.get(nt, []):
            if len(rhs) > 0 and rhs[0] == nt:
                recursive.append(nt)
                break
    return recursive
