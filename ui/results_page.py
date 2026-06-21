"""
results_page.py
------------------
Shared Streamlit rendering helpers used by every parser page to display
grammars, FIRST/FOLLOW sets, item sets / DFA states, parsing tables,
conflicts, and step-by-step parsing traces/results.

These functions only render UI -- they contain no parsing logic.
"""

import pandas as pd
import streamlit as st

from grammar.grammar_reader import Grammar, END_MARKER
from grammar.first_follow import format_set


def display_grammar(grammar: Grammar):
    st.subheader("📜 Grammar")
    lines = [grammar.production_string(nt, rhs) for nt, rhs in grammar.all_productions()]
    st.code("\n".join(lines), language="text")
    col1, col2, col3 = st.columns(3)
    col1.metric("Start Symbol", grammar.start_symbol)
    col2.metric("Non-Terminals", len(grammar.non_terminals))
    col3.metric("Terminals", len(grammar.terminals))


def display_first_follow(grammar: Grammar, first, follow):
    st.subheader("🔹 FIRST and FOLLOW Sets")
    rows = []
    for nt in grammar.non_terminals:
        rows.append({
            "Non-Terminal": nt,
            "FIRST": format_set(first[nt]),
            "FOLLOW": format_set(follow[nt]) if follow else "—",
        })
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def display_conflicts(conflicts):
    if conflicts:
        st.error(f"⚠️ {len(conflicts)} conflict(s) detected")
        for c in conflicts:
            st.warning(c)
    else:
        st.success("✅ No conflicts detected — grammar is compatible with this technique.")


def display_ll1_table(grammar: Grammar, table):
    from tables.ll1_table import table_to_rows
    st.subheader("📊 LL(1) Parsing Table")
    rows, columns = table_to_rows(grammar, table)
    df = pd.DataFrame(rows).set_index("Non-Terminal")
    st.dataframe(df, use_container_width=True)


def display_lr0_states(states, item_to_string_fn):
    st.subheader("🔷 LR(0) Item Sets (States)")
    for i, state in enumerate(states):
        with st.expander(f"State {i}  ({len(state)} item(s))"):
            for item in sorted(state, key=lambda it: item_to_string_fn(it)):
                st.code(item_to_string_fn(item), language="text")


def display_lr1_states(states, item_to_string_fn):
    st.subheader("🔷 LR(1) Item Sets (States)")
    for i, state in enumerate(states):
        with st.expander(f"State {i}  ({len(state)} item(s))"):
            for item in sorted(state, key=lambda it: item_to_string_fn(it)):
                st.code(item_to_string_fn(item), language="text")


def display_transitions(transitions):
    st.subheader("🔀 Transitions")
    rows = [{"From State": i, "Symbol": sym, "To State": j} for (i, sym), j in sorted(transitions.items())]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)


def display_lr_table(grammar: Grammar, action, goto, num_states):
    st.subheader("📊 ACTION / GOTO Table")
    all_terminals = list(grammar.terminals) + [END_MARKER]
    non_terminals = list(grammar.non_terminals)

    rows = []
    for i in range(num_states):
        row = {"State": i}
        for term in all_terminals:
            act = action.get((i, term))
            row[term] = _format_action(act)
        for nt in non_terminals:
            target = goto.get((i, nt))
            row[nt] = str(target) if target is not None else ""
        rows.append(row)

    df = pd.DataFrame(rows).set_index("State")
    st.dataframe(df, use_container_width=True)


def _format_action(act):
    if act is None:
        return ""
    if act[0] == "shift":
        return f"s{act[1]}"
    if act[0] == "reduce":
        rhs_str = " ".join(act[2]) if act[2] else "ε"
        return f"r({act[1]}→{rhs_str})"
    if act[0] == "accept":
        return "acc"
    return str(act)


def display_parse_trace(result):
    st.subheader("🧮 Parsing Trace")
    rows = [
        {"Step": idx + 1, "Stack": s.stack, "Input": s.input_remaining, "Action": s.action}
        for idx, s in enumerate(result.steps)
    ]
    st.dataframe(pd.DataFrame(rows), use_container_width=True, hide_index=True)

    if result.accepted:
        st.success("✅ String ACCEPTED")
    else:
        st.error(f"❌ String REJECTED — {result.error}")
