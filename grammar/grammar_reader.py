"""
grammar_reader.py
------------------
Defines the Grammar data structure and parses raw text input
(entered by the user) into a structured Context-Free Grammar.

Grammar text format (one production per line, alternatives separated by '|',
symbols separated by whitespace, epsilon written as 'e' / 'eps' / 'epsilon' / 'ε'):

    E -> T X
    X -> + T X | e
    T -> F Y
    Y -> * F Y | e
    F -> ( E ) | id

The LEFT-HAND SIDE symbol of the FIRST production line is taken as the
start symbol of the grammar.
"""

from dataclasses import dataclass, field
from typing import Dict, List, Tuple

EPSILON = "ε"
END_MARKER = "$"

EPSILON_ALIASES = {"e", "eps", "epsilon", "ε", "''", '""'}


@dataclass
class Grammar:
    """Structured representation of a context-free grammar."""

    start_symbol: str = ""
    non_terminals: List[str] = field(default_factory=list)
    terminals: List[str] = field(default_factory=list)
    # productions[nt] -> list of right-hand sides, each a tuple of symbols.
    # An empty tuple () represents an epsilon production.
    productions: Dict[str, List[Tuple[str, ...]]] = field(default_factory=dict)

    def all_productions(self) -> List[Tuple[str, Tuple[str, ...]]]:
        """Return a flat numbered list of (lhs, rhs) productions."""
        flat = []
        for nt in self.non_terminals:
            for rhs in self.productions[nt]:
                flat.append((nt, rhs))
        return flat

    def production_string(self, lhs: str, rhs: Tuple[str, ...]) -> str:
        rhs_str = " ".join(rhs) if rhs else EPSILON
        return f"{lhs} -> {rhs_str}"

    def is_terminal(self, symbol: str) -> bool:
        return symbol in self.terminals

    def is_non_terminal(self, symbol: str) -> bool:
        return symbol in self.non_terminals


class GrammarParseError(Exception):
    """Raised when the input grammar text cannot be parsed."""


def _tokenize_rhs(rhs_text: str) -> Tuple[str, ...]:
    rhs_text = rhs_text.strip()
    if rhs_text == "" or rhs_text in EPSILON_ALIASES:
        return tuple()
    tokens = rhs_text.split()
    normalized = []
    for tok in tokens:
        if tok in EPSILON_ALIASES:
            # epsilon mixed in a sequence is meaningless; skip it
            continue
        normalized.append(tok)
    return tuple(normalized)


def parse_grammar(text: str) -> Grammar:
    """
    Parse raw grammar text into a Grammar object.

    Raises:
        GrammarParseError: if the grammar text is malformed.
    """
    if not text or not text.strip():
        raise GrammarParseError("Grammar input is empty.")

    grammar = Grammar()
    lhs_seen_order: List[str] = []
    raw_rhs_by_lhs: Dict[str, List[str]] = {}

    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if "->" not in line:
            raise GrammarParseError(
                f"Line {line_no}: missing '->' in production '{line}'."
            )
        lhs_part, rhs_part = line.split("->", 1)
        lhs = lhs_part.strip()
        if not lhs:
            raise GrammarParseError(f"Line {line_no}: empty left-hand side.")
        if " " in lhs:
            raise GrammarParseError(
                f"Line {line_no}: left-hand side '{lhs}' must be a single symbol."
            )

        if lhs not in raw_rhs_by_lhs:
            raw_rhs_by_lhs[lhs] = []
            lhs_seen_order.append(lhs)

        alternatives = rhs_part.split("|")
        for alt in alternatives:
            raw_rhs_by_lhs[lhs].append(alt)

    if not lhs_seen_order:
        raise GrammarParseError("No valid productions found.")

    grammar.start_symbol = lhs_seen_order[0]
    grammar.non_terminals = list(lhs_seen_order)

    # Build productions with tokenized RHS
    for lhs in lhs_seen_order:
        grammar.productions[lhs] = []
        for alt_text in raw_rhs_by_lhs[lhs]:
            rhs_tuple = _tokenize_rhs(alt_text)
            grammar.productions[lhs].append(rhs_tuple)

    # Determine terminal set: any symbol on a RHS that's not a known non-terminal
    terminal_set = set()
    non_terminal_set = set(grammar.non_terminals)
    for nt in grammar.non_terminals:
        for rhs in grammar.productions[nt]:
            for sym in rhs:
                if sym not in non_terminal_set:
                    terminal_set.add(sym)

    grammar.terminals = sorted(terminal_set)
    return grammar


def augment_grammar(grammar: Grammar) -> Tuple[Grammar, str]:
    """
    Return a new Grammar augmented with a fresh start production S' -> S,
    along with the name of the new augmented start symbol.
    """
    aug_start = grammar.start_symbol + "'"
    while aug_start in grammar.non_terminals:
        aug_start += "'"

    augmented = Grammar(
        start_symbol=aug_start,
        non_terminals=[aug_start] + list(grammar.non_terminals),
        terminals=list(grammar.terminals),
        productions={aug_start: [(grammar.start_symbol,)]},
    )
    for nt in grammar.non_terminals:
        augmented.productions[nt] = list(grammar.productions[nt])

    return augmented, aug_start


def derive_sample_string(grammar: Grammar, max_symbols: int = 25, max_steps: int = 200) -> str:
    """
    Derive one valid (or best-effort) terminal string from the grammar by
    repeatedly expanding the left-most non-terminal. Used to auto-fill the
    "Parse an Input String" box with something that actually belongs to
    whatever grammar the user currently has loaded, instead of a hardcoded
    example that may not even use the same terminals (e.g. "id + id * id"
    makes no sense for a grammar that only has 'a' and 'b').

    Expansion strategy:
      - For the start symbol's very first expansion only: prefer a
        self-recursive, non-empty alternative if one exists, so the
        result shows at least one repetition (e.g. "id + id" rather than
        the bare minimum "id"). This one-time preference cannot loop,
        since it is applied at most once per call.
      - Every expansion after that (including this same non-terminal if
        it recurs later) always takes the plain shortest alternative.
        This is what guarantees termination on recursive grammars: the
        shortest alternative for a recursive non-terminal is virtually
        always its base case (e.g. epsilon, or a single terminal).

    Falls back to a space-joined list of the grammar's terminals if no
    derivation completes within max_steps (e.g. a non-terminal with no
    terminal-only escape at all).
    """
    if not grammar.start_symbol or grammar.start_symbol not in grammar.productions:
        return ""

    sequence: List[str] = [grammar.start_symbol]
    steps = 0
    used_recursive_preference = False

    while any(grammar.is_non_terminal(sym) for sym in sequence):
        steps += 1
        if steps > max_steps or len(sequence) > max_symbols:
            # Give up gracefully rather than hang or return nonsense.
            if grammar.terminals:
                return " ".join(grammar.terminals)
            return ""

        # Left-most non-terminal first (standard left-most derivation).
        idx = next(i for i, sym in enumerate(sequence) if grammar.is_non_terminal(sym))
        nt = sequence[idx]
        alternatives = grammar.productions.get(nt, [])
        if not alternatives:
            if grammar.terminals:
                return " ".join(grammar.terminals)
            return ""

        rhs = None
        if not used_recursive_preference:
            non_empty = [r for r in alternatives if len(r) > 0]
            recursive = [r for r in non_empty if nt in r]
            if recursive:
                rhs = min(recursive, key=len)
            used_recursive_preference = True

        if rhs is None:
            # Plain shortest-first; this is the terminating case for any
            # recursive non-terminal, since its base case is shortest.
            rhs = min(alternatives, key=len)

        sequence = sequence[:idx] + list(rhs) + sequence[idx + 1:]

    return " ".join(sequence)


SAMPLE_GRAMMARS = {
    "Arithmetic Expression (id, +, *, parentheses)": (
        "E -> T X\n"
        "X -> + T X | e\n"
        "T -> F Y\n"
        "Y -> * F Y | e\n"
        "F -> ( E ) | id"
    ),
    "Simple Expression (left recursive, good for LR)": (
        "E -> E + T | T\n"
        "T -> T * F | F\n"
        "F -> ( E ) | id"
    ),
    "Balanced Parentheses": (
        "S -> ( S ) S | e"
    ),
    "Simple Assignment Statement": (
        "S -> id = E\n"
        "E -> E + id | id"
    ),
}
