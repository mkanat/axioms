# Repository Instructions

## Building LaTeX and PDF papers

Markdown papers (`*/relational_foundations_*.md`) are the source of truth. To
generate `.tex` and `.pdf` from a paper (and convert its SVG figures to vector
PDFs):

```bash
python3 tools/latex/build.py space/relational_foundations_of_space.md
```

Pass `--all` to rebuild all papers, or `--tex-only` to generate only `.tex`.

## Protected Axioms

Do not alter the verbatim wording inside `<!-- DO NOT EDIT ... -->` axiom blocks
without explicit user approval.

## Pre-commit hooks

A [prek](https://prek.j178.dev/) pre-commit hook formats Markdown with
[dprint](https://dprint.dev/), configured in `dprint.jsonc`. Other hooks run
ruff on Python, reject `sorry` and debugging commands in Lean, and check that
each committed paper `.tex` and `.pdf` matches its Markdown. prek installs
dprint from npm itself, so it needs only Node.js. Install prek once with
`uv tool install prek`, then enable the hook in each clone with `prek install`.
To format every file, run `prek run --all-files`.

dprint rewraps paragraphs, so a wrapped line can start with text that pandoc
reads as a list marker, such as a parenthesized year inside a list item. Join
such text to the preceding word with a non-breaking space (U+00A0).
