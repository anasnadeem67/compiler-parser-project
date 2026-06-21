"""
home.py
--------
Renders the Streamlit home / landing page.
"""

import streamlit as st


def render_home():
    st.title("⚙️ Compiler Construction Project")
    st.subheader("Implementation and Analysis of Parsing Techniques")

    st.markdown(
        """
This interactive tool lets you enter any **Context-Free Grammar (CFG)** and
explore how five classic parsing techniques handle it:

| Technique | Type | Power |
|---|---|---|
| **LL(1)** | Top-Down (Predictive) | Low |
| **LR(0)** | Bottom-Up | Medium |
| **SLR(1)** | Bottom-Up | High |
| **CLR(1)** | Bottom-Up (Canonical) | Very High |
| **LALR(1)** | Bottom-Up (Merged) | High |

### What you can do
- ✏️ Enter a custom grammar, or pick a built-in sample.
- 🔹 Generate **FIRST** and **FOLLOW** sets.
- 🔷 Build item sets / DFA states and the full **ACTION/GOTO** or **LL(1)** table.
- ⚠️ Detect **FIRST/FIRST**, **FIRST/FOLLOW**, **shift-reduce** and **reduce-reduce** conflicts.
- 🧮 Parse an input string step-by-step and see **Accepted** / **Rejected**.
- 📈 Compare all five techniques side by side.

### How to use
1. Open a parser page from the sidebar (LL(1), LR(0), SLR(1), CLR(1), or LALR(1)).
2. Enter your grammar (or load a sample), click **Generate Parser**.
3. Enter an input string and click **Parse String**.

---
*Use the sidebar to navigate.*
        """
    )

    with st.expander("📥 Grammar input format"):
        st.code(
            "E -> T X\n"
            "X -> + T X | e\n"
            "T -> F Y\n"
            "Y -> * F Y | e\n"
            "F -> ( E ) | id",
            language="text",
        )
        st.markdown(
            "- One production per line, alternatives separated by `|`.\n"
            "- Separate **every symbol with a space** (so multi-character "
            "tokens like `id` are recognized correctly).\n"
            "- Epsilon (empty string) can be written as `e`, `eps`, `epsilon`, or `ε`.\n"
            "- The left-hand side of the **first line** is treated as the start symbol."
        )
