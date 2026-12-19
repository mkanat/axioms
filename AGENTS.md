# Repository Instructions

## Building LaTeX and PDF papers

Markdown papers are the source of truth. This command generates `.tex`, `.pdf`
and vector PDF figures for the space paper and its formalization.

```bash
python3 tools/latex/build.py space/space_from_reason_alone.md space/formalized.md
```

Pass `--all` to rebuild all papers, or `--tex-only` to generate only `.tex`.

Run `python3 tools/latex/build.py --hexagon` to build the combined space
submission with pdfLaTeX. Upload `tmp/hexagon/space.zip` and select `main.tex`
as the root. The build compiles the extracted sources to produce the preview at
`tmp/hexagon/space.pdf`. The ordinary XeLaTeX builds remain separate.

## GitHub Pages site

`.github/workflows/pages.yml` publishes the site on every push to `main`. Only
Markdown reachable by links from the root `README.md` is published, with each
`README.md` as its directory's index. To build it locally into an empty
directory:

```bash
python3 tools/site/build.py tmp/site
```

## Protected Axioms

Do not alter the verbatim wording inside `<!-- DO NOT EDIT ... -->` axiom blocks
without explicit user approval.
