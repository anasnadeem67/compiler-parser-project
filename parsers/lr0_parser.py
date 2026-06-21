"""
lr0_parser.py
--------------
Implements the generic shift-reduce parsing driver used by LR(0), SLR(1),
CLR(1) and LALR(1) parsers (they all share the same driver algorithm --
only the ACTION/GOTO tables differ). Also provides the LR(0)-specific
convenience wrapper.

Fully independent of Streamlit.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

from grammar.grammar_reader import Grammar, END_MARKER
from automata.lr0_automata import build_lr0_automaton
from tables.lr0_table import build_lr0_table


@dataclass
class LRParseStep:
    stack: str
    input_remaining: str
    action: str


@dataclass
class LRResult:
    accepted: bool
    steps: List[LRParseStep] = field(default_factory=list)
    error: str = ""
    conflicts: List[str] = field(default_factory=list)


def tokenize_input(input_string: str) -> List[str]:
    return input_string.strip().split()


def run_shift_reduce_parser(
    grammar_for_terms: Grammar,
    action: Dict[Tuple[int, str], tuple],
    goto: Dict[Tuple[int, str], int],
    input_string: str,
) -> LRResult:
    """
    Generic shift-reduce parsing engine shared by LR(0), SLR(1), CLR(1)
    and LALR(1). `action`/`goto` encode the specific parsing technique.
    """
    tokens = tokenize_input(input_string) + [END_MARKER]
    state_stack: List[int] = [0]
    symbol_stack: List[str] = []
    pos = 0
    steps: List[LRParseStep] = []

    while True:
        state = state_stack[-1]
        current = tokens[pos]

        stack_str = " ".join(
            f"{sym}{st}" for sym, st in zip([""] + symbol_stack, state_stack)
        ).strip()
        stack_str = " ".join(str(x) for x in _interleave(state_stack, symbol_stack))
        input_str = " ".join(tokens[pos:])

        act = action.get((state, current))
        if act is None:
            steps.append(
                LRParseStep(stack_str, input_str, f"Error: no action for state {state}, symbol '{current}'")
            )
            return LRResult(
                accepted=False, steps=steps,
                error=f"No valid action in state {state} on input '{current}'."
            )

        if act[0] == "shift":
            target = act[1]
            steps.append(LRParseStep(stack_str, input_str, f"Shift to state {target}"))
            symbol_stack.append(current)
            state_stack.append(target)
            pos += 1

        elif act[0] == "reduce":
            lhs, rhs = act[1], act[2]
            rhs_str = " ".join(rhs) if rhs else "ε"
            steps.append(
                LRParseStep(stack_str, input_str, f"Reduce by {lhs} -> {rhs_str}")
            )
            for _ in rhs:
                if symbol_stack:
                    symbol_stack.pop()
                state_stack.pop()
            top_state = state_stack[-1]
            goto_target = goto.get((top_state, lhs))
            if goto_target is None:
                return LRResult(
                    accepted=False, steps=steps,
                    error=f"No GOTO entry for state {top_state} on non-terminal '{lhs}'."
                )
            symbol_stack.append(lhs)
            state_stack.append(goto_target)

        elif act[0] == "accept":
            steps.append(LRParseStep(stack_str, input_str, "Accept"))
            return LRResult(accepted=True, steps=steps)

        else:
            return LRResult(accepted=False, steps=steps, error="Unknown action encountered.")


def _interleave(state_stack: List[int], symbol_stack: List[str]) -> List[str]:
    """Interleave state numbers and symbols the way LR parse traces are usually shown:
    state0 sym1 state1 sym2 state2 ..."""
    out = [str(state_stack[0])]
    for i, sym in enumerate(symbol_stack):
        out.append(sym)
        out.append(str(state_stack[i + 1]))
    return out


def build_lr0_parser(grammar: Grammar):
    """
    Construct everything needed for LR(0) parsing:
    states, transitions, augmented grammar, action/goto tables, conflicts.
    """
    states, transitions, augmented, aug_start = build_lr0_automaton(grammar)
    action, goto, conflicts = build_lr0_table(states, transitions, augmented, aug_start)
    return states, transitions, augmented, aug_start, action, goto, conflicts


def parse_lr0(grammar: Grammar, action, goto, input_string: str) -> LRResult:
    return run_shift_reduce_parser(grammar, action, goto, input_string)
