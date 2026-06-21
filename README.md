# Implementation and Analysis of Parsing Techniques

A Compiler Construction course project: a Python + Streamlit application
that implements and compares five classic parsing techniques —
**LL(1)**, **LR(0)**, **SLR(1)**, **CLR(1)**, and **LALR(1)**.

The system accepts a user-defined Context-Free Grammar (CFG), constructs
the relevant parser structures (FIRST/FOLLOW sets, item sets / automata,
parsing tables), parses an input string, reports **Accepted** /
**Rejected**, and detects parsing conflicts.

## Features

- ✏️ Custom grammar input (or built-in sample grammars)
- 🔹 FIRST and FOLLOW set computation
- 🔷 LR(0), Canonical LR(1) item-set construction (closure, goto, DFA states)
- 📊 LL(1) predictive table and LR-family ACTION/GOTO tables
- ⚠️ Conflict detection: FIRST/FIRST, FIRST/FOLLOW, shift-reduce, reduce-reduce
- 🧮 Step-by-step parsing trace with Accept/Reject result
- 📈 Side-by-side comparison of all five techniques (state counts, conflicts, theory)
- ⬇️ CSV export of parsing tables

## Tech Stack

- **Backend:** Python 3
- **Frontend:** Streamlit
- **Deployment:** GitHub + Streamlit Community Cloud

## Project Structure

```
compiler_parser_project/
│
├── app.py                     # Streamlit entry point (sidebar navigation)
│
├── parsers/                   # Parsing drivers (build + run each technique)
│   ├── ll1_parser.py
│   ├── lr0_parser.py          # also holds the shared shift-reduce engine
│   ├── slr1_parser.py
│   ├── clr1_parser.py
│   └── lalr1_parser.py
│
├── grammar/                   # Grammar parsing / validation / FIRST / FOLLOW
│   ├── grammar_reader.py
│   ├── first_follow.py
│   └── grammar_validator.py
│
├── automata/                  # Item sets, closure, goto, canonical collections
│   ├── lr0_automata.py
│   ├── slr_automata.py        # reuses lr0_automata (same item sets)
│   ├── clr_automata.py        # LR(1) items with lookahead
│   └── lalr_automata.py       # merges LR(1) states by core
│
├── tables/                    # ACTION/GOTO and LL(1) table construction
│   ├── ll1_table.py
│   ├── lr0_table.py
│   ├── slr_table.py
│   ├── clr_table.py
│   └── lalr_table.py
│
├── ui/                        # Streamlit pages (UI layer only)
│   ├── home.py
│   ├── parser_page.py
│   ├── results_page.py
│   └── comparison_page.py
│
├── tests/                     # Unit tests (no Streamlit dependency)
│   ├── test_ll1.py
│   ├── test_lr0.py
│   ├── test_slr.py
│   ├── test_clr.py
│   └── test_lalr.py
│
├── reports/                   # Place generated/exported reports here
├── assets/                    # Screenshots / diagrams for the report
├── requirements.txt
└── README.md
```

## Design Principle

**Parser logic is completely independent of the Streamlit UI.** Every
module under `grammar/`, `automata/`, `tables/`, and `parsers/` is plain
Python with no Streamlit import — it can be used from a script, a test
suite, or any other interface. The `ui/` modules only call these
functions and render results; `app.py` only wires up navigation.

## Getting Started

### 1. Install dependencies

```bash
pip install -r requirements.txt
```

### 2. Run the app

```bash
streamlit run app.py
```

### 3. Run the tests

```bash
python -m unittest discover -s tests -v
```

## Grammar Input Format

```
E -> T X
X -> + T X | e
T -> F Y
Y -> * F Y | e
F -> ( E ) | id
```

- One production per line; alternatives separated by `|`.
- **Separate every symbol with a space** (so multi-character tokens like
  `id` are read correctly, e.g. write `E -> T X`, not `E->TX`).
- Epsilon (empty production) can be written as `e`, `eps`, `epsilon`, or `ε`.
- The left-hand side of the **first** line is treated as the start symbol.

## How Each Technique Differs (Quick Reference)

| Technique | Lookahead used for reduce | Typical state count | Power |
|---|---|---|---|
| LR(0)   | None (always reduce)         | smallest            | weakest — most conflicts |
| SLR(1)  | FOLLOW(A) (grammar-wide)     | same as LR(0)        | medium |
| CLR(1)  | Item-specific lookahead       | largest              | strongest |
| LALR(1) | Item-specific, states merged by core | same as LR(0)/SLR(1) | nearly as strong as CLR(1) |

This is demonstrated live in the app: try the classic grammar
`S -> L = R | R`, `L -> * R | id`, `R -> L` — it has a conflict under
SLR(1) but **not** under CLR(1) or LALR(1).

## Deployment

1. Push this repository to GitHub.
2. Go to [share.streamlit.io](https://share.streamlit.io) (Streamlit
   Community Cloud), connect the repository, and set `app.py` as the
   entry point.
3. The app will be available at `https://your-project.streamlit.app`.

## Sample Test Strings

**Valid:** `id + id`, `id * id`, `( id + id )`
**Invalid:** `+ id`, `id *`, `( ( id`

(Remember to space-separate tokens, e.g. `id + id * id`.)
