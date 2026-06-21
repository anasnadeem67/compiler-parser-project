"""
comparison_page.py
---------------------
Renders the comparison / analysis page: a static feature comparison
table, plus an optional live comparison that runs the same grammar
through all five techniques and reports state counts and conflicts.
"""

import pandas as pd
import streamlit as st

from grammar.grammar_reader import parse_grammar, GrammarParseError, SAMPLE_GRAMMARS
from grammar.grammar_validator import validate_grammar


COMPARISON_TABLE = [
    {"Feature": "Type", "LL(1)": "Top Down", "LR(0)": "Bottom Up", "SLR(1)": "Bottom Up", "CLR(1)": "Bottom Up", "LALR(1)": "Bottom Up"},
    {"Feature": "Power", "LL(1)": "Low", "LR(0)": "Medium", "SLR(1)": "High", "CLR(1)": "Very High", "LALR(1)": "High"},
    {"Feature": "Conflicts", "LL(1)": "Less", "LR(0)": "More", "SLR(1)": "Less", "CLR(1)": "Least", "LALR(1)": "Very Less"},
    {"Feature": "Memory", "LL(1)": "Low", "LR(0)": "Medium", "SLR(1)": "Medium", "CLR(1)": "High", "LALR(1)": "Medium"},
    {"Feature": "Industry Use", "LL(1)": "Low", "LR(0)": "Low", "SLR(1)": "Medium", "CLR(1)": "Low", "LALR(1)": "High"},
]


def render_comparison_page():
    st.title("📈 Comparison & Analysis")

    st.subheader("Feature Comparison")
    df = pd.DataFrame(COMPARISON_TABLE).set_index("Feature")
    st.dataframe(df, use_container_width=True)

    st.markdown(
        """
**Key takeaways**
- **LL(1)** is the simplest and fastest, but rejects many useful grammars
  (e.g. left-recursive ones) and is limited to one-token lookahead from the top down.
- **LR(0)** is the weakest bottom-up technique — it makes reduce decisions
  with *no* lookahead at all, so it suffers the most shift-reduce/reduce-reduce conflicts.
- **SLR(1)** fixes many LR(0) conflicts cheaply using FOLLOW sets, but can
  still over-approximate (FOLLOW is grammar-wide, not state-specific).
- **CLR(1)** is the most powerful — each item carries its own precise
  lookahead — but the state count (and memory) can explode.
- **LALR(1)** merges CLR(1) states with the same core, recovering almost
  all of CLR(1)'s power with state counts equal to LR(0)/SLR(1). This is
  why most real-world parser generators (e.g. **yacc**, **bison**) use LALR(1).
        """
    )

    st.divider()
    st.subheader("🔬 Live Comparison (run a grammar through all 5 techniques)")

    sample_choice = st.selectbox(
        "Load a sample grammar (optional)",
        ["-- custom --"] + list(SAMPLE_GRAMMARS.keys()),
        key="cmp_sample_select",
    )
    default_text = SAMPLE_GRAMMARS[sample_choice] if sample_choice != "-- custom --" else (
        st.session_state.get("cmp_grammar_text", list(SAMPLE_GRAMMARS.values())[0])
    )
    grammar_text = st.text_area("Grammar", value=default_text, height=150, key="cmp_textarea")

    if st.button("Run Comparison", type="primary"):
        st.session_state["cmp_grammar_text"] = grammar_text
        try:
            grammar = parse_grammar(grammar_text)
            errors = validate_grammar(grammar)
            if errors:
                for e in errors:
                    st.warning(e)
                return
        except GrammarParseError as e:
            st.error(str(e))
            return

        results = _run_all(grammar)
        result_df = pd.DataFrame(results)
        st.dataframe(result_df, use_container_width=True, hide_index=True)


def _run_all(grammar):
    rows = []

    from parsers.ll1_parser import build_ll1_parser
    _first, _follow, _table, conflicts = build_ll1_parser(grammar)
    rows.append({"Technique": "LL(1)", "States": "—", "Conflicts": len(conflicts)})

    from parsers.lr0_parser import build_lr0_parser
    states, *_rest, conflicts = build_lr0_parser(grammar)
    rows.append({"Technique": "LR(0)", "States": len(states), "Conflicts": len(conflicts)})

    from parsers.slr1_parser import build_slr_parser
    states, t, aug, aug_s, action, goto, conflicts, first, follow = build_slr_parser(grammar)
    rows.append({"Technique": "SLR(1)", "States": len(states), "Conflicts": len(conflicts)})

    from parsers.clr1_parser import build_clr_parser
    states, t, aug, aug_s, action, goto, conflicts = build_clr_parser(grammar)
    rows.append({"Technique": "CLR(1)", "States": len(states), "Conflicts": len(conflicts)})

    from parsers.lalr1_parser import build_lalr_parser
    states, t, aug, aug_s, action, goto, conflicts, merge_map = build_lalr_parser(grammar)
    rows.append({"Technique": "LALR(1)", "States": len(states), "Conflicts": len(conflicts)})

    return rows
