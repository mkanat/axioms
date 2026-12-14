# Repository Instructions

## Building LaTeX and PDF papers

Markdown papers (`**/relational_foundations_*.md`) are the source of truth. To
generate `.tex` and `.pdf` from a paper (and convert its SVG figures to vector
PDFs):

```bash
python3 tools/latex/build.py space/archived/relational_foundations_of_space.md
```

Pass `--all` to rebuild all papers, or `--tex-only` to generate only `.tex`.

## Protected Axioms

Do not alter the verbatim wording inside `<!-- DO NOT EDIT ... -->` axiom blocks
without explicit user approval.
