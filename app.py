"""
app.py
-------
Main Streamlit application entry point.

Implementation and Analysis of Parsing Techniques
Compiler Construction Project

Run with:
    streamlit run app.py
"""

import streamlit as st

from ui.home import render_home
from ui.parser_page import render_parser_page
from ui.comparison_page import render_comparison_page

st.set_page_config(
    page_title="Compiler Construction — Parsing Techniques",
    page_icon="⚙️",
    layout="wide",
)

PAGES = ["Home", "LL(1)", "LR(0)", "SLR(1)", "CLR(1)", "LALR(1)", "Comparison", "About"]

st.markdown(
    """
    <style>
    /* Base colors come from .streamlit/config.toml ([theme] base="dark").
       This block only adds polish on top of that theme — it never sets
       a background/text color pair on its own, so nothing here can
       create the "invisible text" problem of a half-applied theme. */

    /* Sidebar radio labels: full opacity, clear active vs inactive state */
    section[data-testid="stSidebar"] label {
        color: #e6e8ee !important;
        opacity: 1 !important;
        font-size: 0.95rem;
    }
    section[data-testid="stSidebar"] label:hover {
        color: #7c9eff !important;
    }

    /* Sidebar captions (project name / subtitle at the bottom) */
    section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
        color: #9aa0ad !important;
        opacity: 1 !important;
    }

    /* Headings: slightly brighter than body text for clear hierarchy */
    h1, h2, h3 { color: #f5f6fa !important; }

    /* Markdown tables (e.g. the technique-comparison table on Home) */
    table {
        color: #e6e8ee !important;
        border-collapse: collapse;
        width: 100%;
    }
    table th {
        background-color: #1d212c !important;
        color: #f5f6fa !important;
        border: 1px solid #2a2f3d !important;
        padding: 0.5rem 0.75rem;
    }
    table td {
        border: 1px solid #2a2f3d !important;
        padding: 0.5rem 0.75rem;
    }

    /* st.dataframe / st.table widgets (parsing tables, FIRST/FOLLOW sets) */
    [data-testid="stDataFrame"], [data-testid="stTable"] {
        background-color: #161922 !important;
    }

    /* Code blocks (grammar samples) */
    code, pre {
        background-color: #1d212c !important;
        color: #e6e8ee !important;
    }

    /* Expander headers (e.g. "Grammar input format") */
    [data-testid="stExpander"] summary {
        color: #e6e8ee !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("⚙️ Navigation")
    page = st.radio("Go to", PAGES, label_visibility="collapsed")
    st.divider()
    st.caption("Compiler Construction Project")
    st.caption("Implementation and Analysis of Parsing Techniques")

if page == "Home":
    render_home()
elif page in ("LL(1)", "LR(0)", "SLR(1)", "CLR(1)", "LALR(1)"):
    render_parser_page(page)
elif page == "Comparison":
    render_comparison_page()
elif page == "About":
    st.title("ℹ️ About")
    st.markdown(
        """
### Project
**Implementation and Analysis of Parsing Techniques** — a Compiler
Construction course project.

### Techniques implemented
- LL(1) Predictive Parser
- LR(0) Parser
- SLR(1) Parser
- CLR(1) (Canonical LR(1)) Parser
- LALR(1) Parser

### Design principle
Parser logic (grammar handling, FIRST/FOLLOW, automata, parsing tables,
and the parsing drivers) is kept completely independent of the Streamlit
UI. Every module under `grammar/`, `automata/`, `tables/`, and `parsers/`
can be imported and used from plain Python (see `tests/`) without
Streamlit installed.

### Tech stack
- **Backend:** Python 3
- **Frontend:** Streamlit
- **Deployment:** GitHub + Streamlit Community Cloud
        """
    )
