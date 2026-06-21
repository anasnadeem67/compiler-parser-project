"""
parser_page.py
----------------
Generic Streamlit page that drives grammar input, parser construction,
and string parsing for any of the five techniques (LL1, LR0, SLR1, CLR1,
LALR1). Only this UI layer imports Streamlit; all parsing logic lives in
grammar/, automata/, tables/, and parsers/.
"""

import pandas as pd
import streamlit as st

from grammar.grammar_reader import (
    parse_grammar,
    augment_grammar,
    derive_sample_string,
    GrammarParseError,
    SAMPLE_GRAMMARS,
)
from grammar.grammar_validator import validate_grammar
from grammar.first_follow import compute_first_sets, compute_follow_sets

from ui.results_page import (
    display_grammar,
    display_first_follow,
    display_conflicts,
    display_ll1_table,
    display_lr0_states,
    display_lr1_states,
    display_transitions,
    display_lr_table,
    display_parse_trace,
)

PARSER_INFO = {
    "LL(1)": {
        "description": "Top-down predictive parser driven by a parsing table built from FIRST and FOLLOW sets.",
    },
    "LR(0)": {
        "description": "Bottom-up shift-reduce parser using item sets with **no lookahead** for reduce decisions.",
    },
    "SLR(1)": {
        "description": "Bottom-up parser using LR(0) item sets, but restricting reduce actions using FOLLOW sets.",
    },
    "CLR(1)": {
        "description": "Bottom-up parser using Canonical LR(1) item sets carrying explicit lookaheads — most powerful, most states.",
    },
    "LALR(1)": {
        "description": "Bottom-up parser using LR(1) item sets merged by core — nearly as powerful as CLR(1) with far fewer states.",
    },
}


def render_parser_page(parser_type: str):
    st.title(f"{parser_type} Parser")
    st.caption(PARSER_INFO[parser_type]["description"])

    state_prefix = parser_type.replace("(", "").replace(")", "")
    grammar_key = f"{state_prefix}_grammar_text"
    built_key = f"{state_prefix}_built"
    input_string_key = f"{state_prefix}_input_string"

    if grammar_key not in st.session_state:
        st.session_state[grammar_key] = list(SAMPLE_GRAMMARS.values())[0]

    # --- Grammar input area ---
    st.subheader("✏️ Grammar Input")

    def _on_sample_change():
        choice = st.session_state[f"{state_prefix}_sample_select"]
        if choice != "-- custom --":
            # grammar_key IS the text_area's own widget key below, so
            # writing to it here (inside the callback, before the
            # widget re-renders) updates the textarea immediately —
            # no extra rerun needed.
            st.session_state[grammar_key] = SAMPLE_GRAMMARS[choice]

    st.selectbox(
        "Load a sample grammar (optional)",
        ["-- custom --"] + list(SAMPLE_GRAMMARS.keys()),
        key=f"{state_prefix}_sample_select",
        on_change=_on_sample_change,
    )

    grammar_text = st.text_area(
        "Enter Context-Free Grammar",
        height=170,
        key=grammar_key,
    )

    col1, col2, col3 = st.columns(3)
    generate_clicked = col1.button("🛠️ Generate Parser", key=f"{state_prefix}_gen", type="primary")
    reset_clicked = col3.button("🔄 Reset", key=f"{state_prefix}_reset")

    if reset_clicked:
        st.session_state.pop(built_key, None)
        st.session_state.pop(grammar_key, None)
        st.session_state.pop(input_string_key, None)
        st.rerun()

    if generate_clicked:
        try:
            grammar = parse_grammar(grammar_text)
            errors = validate_grammar(grammar)
            if errors:
                st.session_state[built_key] = {"errors": errors}
            else:
                st.session_state[built_key] = _build(parser_type, grammar)
                # Auto-fill the input-string box with a string that
                # actually belongs to *this* grammar's own terminals,
                # instead of a generic hardcoded example.
                st.session_state[input_string_key] = derive_sample_string(grammar)
        except GrammarParseError as e:
            st.session_state[built_key] = {"errors": [str(e)]}

    if built_key not in st.session_state:
        st.info("Enter a grammar above and click **Generate Parser** to begin.")
        return

    built = st.session_state[built_key]

    if "errors" in built:
        st.error("Grammar validation failed:")
        for e in built["errors"]:
            st.warning(e)
        return

    grammar = built["grammar"]
    display_grammar(grammar)

    # --- Technique-specific structures ---
    if parser_type == "LL(1)":
        display_first_follow(grammar, built["first"], built["follow"])
        display_conflicts(built["conflicts"])
        display_ll1_table(grammar, built["table"])
    else:
        if parser_type in ("LR(0)", "SLR(1)"):
            display_lr0_states(built["states"], built["item_to_string"])
        else:
            display_lr1_states(built["states"], built["item_to_string"])

        if parser_type == "SLR(1)":
            display_first_follow(grammar, built["first"], built["follow"])

        display_transitions(built["transitions"])
        display_conflicts(built["conflicts"])
        display_lr_table(grammar, built["action"], built["goto"], len(built["states"]))

        if parser_type == "LALR(1)":
            st.info(
                f"ℹ️ LALR(1) merged the {built['canonical_state_count']} canonical LR(1) states "
                f"down to **{len(built['states'])} states** by combining states with identical cores."
            )

    _export_section(parser_type, built)

    # --- String parsing ---
    st.divider()
    st.subheader("🧵 Parse an Input String")

    if input_string_key not in st.session_state:
        # First time this page is opened, before any "Generate Parser"
        # click has happened yet for this technique.
        st.session_state[input_string_key] = derive_sample_string(grammar)

    input_string = st.text_input(
        "Input string (space-separated tokens)",
        key=input_string_key,
    )
    parse_clicked = st.button("▶️ Parse String", key=f"{state_prefix}_parse")

    if parse_clicked:
        result = _run_parse(parser_type, grammar, built, input_string)
        display_parse_trace(result)


def _build(parser_type: str, grammar):
    """Build all structures needed for a given parser type. Returns a dict."""
    if parser_type == "LL(1)":
        from parsers.ll1_parser import build_ll1_parser
        first, follow, table, conflicts = build_ll1_parser(grammar)
        return {
            "grammar": grammar, "first": first, "follow": follow,
            "table": table, "conflicts": conflicts,
        }

    if parser_type == "LR(0)":
        from parsers.lr0_parser import build_lr0_parser
        from automata.lr0_automata import item_to_string
        states, transitions, augmented, aug_start, action, goto, conflicts = build_lr0_parser(grammar)
        return {
            "grammar": grammar, "states": states, "transitions": transitions,
            "augmented": augmented, "aug_start": aug_start, "action": action,
            "goto": goto, "conflicts": conflicts, "item_to_string": item_to_string,
        }

    if parser_type == "SLR(1)":
        from parsers.slr1_parser import build_slr_parser
        from automata.lr0_automata import item_to_string
        states, transitions, augmented, aug_start, action, goto, conflicts, first, follow = build_slr_parser(grammar)
        return {
            "grammar": grammar, "states": states, "transitions": transitions,
            "augmented": augmented, "aug_start": aug_start, "action": action,
            "goto": goto, "conflicts": conflicts, "item_to_string": item_to_string,
            "first": first, "follow": follow,
        }

    if parser_type == "CLR(1)":
        from parsers.clr1_parser import build_clr_parser
        from automata.clr_automata import item1_to_string
        states, transitions, augmented, aug_start, action, goto, conflicts = build_clr_parser(grammar)
        return {
            "grammar": grammar, "states": states, "transitions": transitions,
            "augmented": augmented, "aug_start": aug_start, "action": action,
            "goto": goto, "conflicts": conflicts, "item_to_string": item1_to_string,
        }

    if parser_type == "LALR(1)":
        from parsers.lalr1_parser import build_lalr_parser
        from automata.clr_automata import build_lr1_automaton, item1_to_string
        states, transitions, augmented, aug_start, action, goto, conflicts, merge_map = build_lalr_parser(grammar)
        canonical_states, *_ = build_lr1_automaton(grammar)
        return {
            "grammar": grammar, "states": states, "transitions": transitions,
            "augmented": augmented, "aug_start": aug_start, "action": action,
            "goto": goto, "conflicts": conflicts, "item_to_string": item1_to_string,
            "canonical_state_count": len(canonical_states),
        }

    raise ValueError(f"Unknown parser type: {parser_type}")


def _run_parse(parser_type: str, grammar, built, input_string: str):
    if parser_type == "LL(1)":
        from parsers.ll1_parser import parse_ll1
        return parse_ll1(grammar, built["table"], input_string)

    from parsers.lr0_parser import run_shift_reduce_parser
    return run_shift_reduce_parser(grammar, built["action"], built["goto"], input_string)


def _export_section(parser_type: str, built):
    with st.expander("⬇️ Export Results"):
        grammar = built["grammar"]
        if parser_type == "LL(1)":
            from tables.ll1_table import table_to_rows
            rows, _ = table_to_rows(grammar, built["table"])
            df = pd.DataFrame(rows)
        else:
            from ui.results_page import _format_action
            all_terminals = list(grammar.terminals) + ["$"]
            rows = []
            for i in range(len(built["states"])):
                row = {"State": i}
                for term in all_terminals:
                    row[term] = _format_action(built["action"].get((i, term)))
                for nt in grammar.non_terminals:
                    target = built["goto"].get((i, nt))
                    row[nt] = str(target) if target is not None else ""
                rows.append(row)
            df = pd.DataFrame(rows)

        csv = df.to_csv(index=False).encode("utf-8")
        st.download_button(
            "Download Parsing Table (CSV)",
            data=csv,
            file_name=f"{parser_type.replace('(', '').replace(')', '')}_table.csv",
            mime="text/csv",
        )
