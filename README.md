# PDF Search Engine 🔍

Project for the **Algorithms and Data Structures** course - a search engine over the contents of a PDF book, built on a **Trie** (for word indexing and autocomplete) and a **graph of pages** (for relevance ranking based on cross-page references), with both a CLI and a `customtkinter` GUI.

## Contents

- [About the project](#about-the-project)
- [Features](#features)
- [Project structure](#project-structure)
- [How it works](#how-it-works)
- [Installation](#installation)
- [Running the app](#running-the-app)
- [Query syntax](#query-syntax)
- [Rebuilding the index for a different PDF](#rebuilding-the-index-for-a-different-pdf)
- [Known limitations](#known-limitations)
- [Ideas for further development](#ideas-for-further-development)
- [Author](#author)

## About the project

The engine indexes every page of a PDF (`file.pdf`) word by word, then lets you search that content with boolean operators, exact phrases, and prefix autocomplete, returning ranked results with the matching line and the page number, with pagination and PDF export of the results.

## Features

- 🌲 **Trie-based word index** - every word maps to its exact `(page, row, index)` position(s) in the document
- 🔗 **Page reference graph** - pages that mention/reference each other (e.g. "see page 55") are linked, and that link structure boosts a page's relevance score
- 🔤 Boolean queries: `and`, `not`, and implicit `or` between terms
- 💬 Exact phrase search using quotes (`"..."` or `'...'`)
- ⌨️ Prefix autocomplete (trailing `*`, e.g. `algo*`)
- 🤔 "Did you mean?" suggestions (Levenshtein distance) when a query has no matches
- 📄 Paginated results (5 per page) with `<` / `>` navigation
- ⬇️ Export the currently visible results to a new `results.pdf`
- 🖥️ Both a GUI (`gui.py`) and a terminal/CLI version (`main.py`)

![Search engine GUI](screenshots/gui.png)

## Project structure

```
.
├── main.py           # CLI version of the search engine
├── gui.py            # customtkinter GUI - search box, pagination, PDF export
├── trie.py           # Trie class - word indexing, prefix search, phrase search, spelling suggestions
├── graph.py          # Node/graph - page reference graph and relevance scoring
├── parser.py         # PDF <-> text helpers (extracting a page's text/lines, splitting a PDF into per-page .txt files)
├── file.pdf           # Source PDF that gets indexed
├── trie.pkl           # Pre-built, pickled Trie index for file.pdf
├── graph.pkl          # Pre-built, pickled page-reference graph for file.pdf
├── parsed_file/       # file.pdf split into one plain-text file per page (used to build trie.pkl/graph.pkl)
├── results.pdf        # Generated when you use the "download results" button (not tracked in git)
└── requirements.txt
```

## How it works

1. **Parsing** (`parser.parse_pdf_to_txt`): each page of `file.pdf` is extracted as plain text (special characters stripped) and saved as `parsed_file/<page_number>.txt`.
2. **Indexing** (`trie.make_trie`): every word in every page is inserted into a Trie, storing the `(page, row, index)` of each occurrence, which enables O(word length) exact lookup and prefix search regardless of how many pages there are.
3. **Reference graph** (`graph.make_graph`): each page's text is scanned for mentions like *"page 55"*; a directed edge is added between the page containing the mention and the page being referenced. This builds a small citation-style graph between pages.
4. **Query time** (`graph.calculate_values` + `calculate_value`): for the words in a query, the Trie returns which pages contain them and how often. Each candidate page then gets a relevance score combining:
   - how many distinct query words it contains
   - how many total occurrences of those words it has
   - how many occurrences of query words appear on pages **that reference it**
   - how many occurrences of query words appear on pages **that it references**

   Pages are ranked by that combined score, highest first.
5. **Boolean/phrase handling** (`main.py`): `and`/`not` are applied as filters on top of the base ranked list; a quoted phrase is instead resolved by walking the Trie's per-word position lists to find pages where the words appear consecutively.

## Installation

Python 3.9+ is required.

```bash
git clone <your-repository-url>
cd <repository-name>
python -m venv .venv
source .venv/bin/activate   # on Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

## Running the app

GUI:
```bash
python gui.py
```

CLI:
```bash
python main.py
```

Both reuse the pre-built `trie.pkl` and `graph.pkl` that ship with the repo, so no indexing step is needed to just try it out.

## Query syntax

| Query | Meaning |
|---|---|
| `algorithm` | pages containing "algorithm" |
| `algorithm sorting` | pages containing "algorithm" **or** "sorting" (ranked by relevance) |
| `algorithm and sorting` | pages containing **both** words |
| `algorithm not recursive` | pages with "algorithm" but **without** "recursive" |
| `"binary search tree"` | exact phrase match (words must appear consecutively) |
| `algo*` | autocomplete - lists indexed words starting with "algo" |

If a query returns no results, the app suggests the closest indexed words instead.

## Rebuilding the index for a different PDF

There's currently no single command for this - it's a manual, three-step process in a Python shell:

```python
import parser, trie, graph

parser.parse_pdf_to_txt("your_file.pdf", "parsed_file")

words_trie = trie.make_trie("parsed_file")
trie.save_trie(words_trie, "trie.pkl")

pages_graph = graph.make_graph("parsed_file")
graph.save_graph(pages_graph, "graph.pkl")
```

## Known limitations

- The mapping from a "page N" mention in the text to an actual PDF page index has a hardcoded `+22` offset (`graph.make_graph`) - this was tuned for `file.pdf`'s specific front matter/table of contents and will need adjusting for a different book.
- There's no dedicated build script/CLI flag for re-indexing a new PDF (see above) - it has to be done manually.
- Text extraction strips all punctuation (`parser.py`), so phrase search only works on the words themselves, not on exact original formatting.
- Ranking weights in `graph.calculate_value` are hardcoded constants rather than configurable.

## Ideas for further development

- Add a single CLI command/flag to (re)build `trie.pkl`/`graph.pkl` from any PDF
- Make the page-offset and ranking weights configurable instead of hardcoded
- Highlight the matched query words within the result snippet
- Unit tests for `Trie.search_phrase`, `Trie.suggest_alternatives`, and `graph.calculate_value`

## Author
Stefan Ilić
- Project made as part of the *Algorithms and Data Structures* course (2nd semester, 2024).
