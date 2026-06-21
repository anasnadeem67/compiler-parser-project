"""
slr_automata.py
-----------------
SLR(1) parsing uses exactly the same canonical collection of LR(0) item
sets as the LR(0) parser; the only difference is that reduce actions are
restricted using FOLLOW sets instead of being applied for every terminal.

This module re-exports the LR(0) automaton builder so that the project
structure keeps automata construction logically separated per technique,
while avoiding duplicated closure/goto logic.
"""

from automata.lr0_automata import (  # noqa: F401
    Item,
    State,
    item_to_string,
    closure_lr0,
    goto_lr0,
    build_lr0_automaton as build_slr_automaton,
)
