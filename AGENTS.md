# Repository Instructions

## Building LaTeX and PDF papers

Markdown papers are the source of truth. This command generates `.tex`, `.pdf`
and vector PDF figures for the space paper and its formalization.

```bash
python3 tools/latex/build.py space/space_from_reason_alone.md space/formalized.md
```

Pass `--all` to rebuild all papers, or `--tex-only` to generate only `.tex`.

## Protected Axioms

Do not alter the verbatim wording inside `<!-- DO NOT EDIT ... -->` axiom blocks
without explicit user approval.
