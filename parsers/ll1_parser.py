"""
ll1_parser.py
--------------
Implements LL(1) predictive parsing using a stack-based driver and the
parsing table produced by tables/ll1_table.py.

This module is fully independent of Streamlit; it can be imported and
used from any Python context (CLI, tests, web UI, etc.).
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from grammar.grammar_reader import Grammar, EPSILON, END_MARKER
from grammar.first_follow import compute_first_sets, compute_follow_sets
from tables.ll1_table import build_ll1_table


@dataclass
class LL1ParseStep:
    stack: str
    input_remaining: str
    action: str


@dataclass
class LL1Result:
    accepted: bool
    steps: List[LL1ParseStep] = field(default_factory=list)
    error: str = ""
    conflicts: List[str] = field(default_factory=list)


def tokenize_input(input_string: str) -> List[str]:
    """Split a raw input string into tokens (whitespace separated)."""
    return input_string.strip().split()


def build_ll1_parser(grammar: Grammar):
    """
    Construct everything needed to run the LL(1) parser:
    FIRST sets, FOLLOW sets, and the parsing table.
    """
    first = compute_first_sets(grammar)
    follow = compute_follow_sets(grammar, first)
    table, conflicts = build_ll1_table(grammar, first, follow)
    return first, follow, table, conflicts


def parse_ll1(grammar: Grammar, table: Dict[Tuple[str, str], Tuple[str, Tuple[str, ...]]],
              input_string: str, max_steps: int = 10000) -> LL1Result:
    """Run the LL(1) predictive parsing algorithm on an input string."""
    tokens = tokenize_input(input_string) + [END_MARKER]
    stack: List[str] = [END_MARKER, grammar.start_symbol]
    pos = 0
    steps: List[LL1ParseStep] = []
    step_count = 0

    while stack:
        step_count += 1
        if step_count > max_steps:
            # A predictive table entry can point back to a production
            # that re-pushes the same non-terminal without consuming any
            # input (e.g. a left-recursive rule like E -> E + T that was
            # typed into a grammar despite LL(1) not supporting left
            # recursion). That loops forever instead of erroring, so we
            # cap the step count and report it as a parser-level problem
            # rather than letting the app hang.
            steps.append(
                LL1ParseStep("", "", "Error: exceeded maximum parsing steps")
            )
            return LL1Result(
                accepted=False, steps=steps,
                error=(
                    "Parsing did not terminate within "
                    f"{max_steps} steps. This usually means the grammar is "
                    "left-recursive or otherwise not suitable for LL(1) "
                    "parsing — try removing left recursion, or use one of "
                    "the LR-family parsers instead."
                ),
            )

        top = stack[-1]
        current = tokens[pos]

        stack_str = " ".join(reversed(stack))
        input_str = " ".join(tokens[pos:])

        if top == END_MARKER and current == END_MARKER:
            steps.append(LL1ParseStep(stack_str, input_str, "Accept"))
            return LL1Result(accepted=True, steps=steps)

        if grammar.is_terminal(top) or top == END_MARKER:
            if top == current:
                steps.append(LL1ParseStep(stack_str, input_str, f"Match '{top}'"))
                stack.pop()
                pos += 1
            else:
                steps.append(
                    LL1ParseStep(stack_str, input_str, f"Error: expected '{top}' got '{current}'")
                )
                return LL1Result(
                    accepted=False, steps=steps,
                    error=f"Expected '{top}' but found '{current}'."
                )
        else:
            key = (top, current)
            if key not in table:
                steps.append(
                    LL1ParseStep(stack_str, input_str, f"Error: no rule for ({top}, {current})")
                )
                return LL1Result(
                    accepted=False, steps=steps,
                    error=f"No production for non-terminal '{top}' on input '{current}'."
                )
            lhs, rhs = table[key]
            action = f"Output {grammar.production_string(lhs, rhs)}"
            steps.append(LL1ParseStep(stack_str, input_str, action))
            stack.pop()
            for sym in reversed(rhs):
                stack.append(sym)

    return LL1Result(accepted=False, steps=steps, error="Stack emptied unexpectedly.")
