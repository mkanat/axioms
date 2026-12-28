# Repository Instructions

## Python

`pyproject.toml` and `uv.lock` pin the Python tools and dependencies. Most
scripts need only the standard library and run with plain `python3` (3.12 or
later). The `inference` dependency group provides PyTorch, and `gcd-search`
provides Z3.

```bash
prek run ruff-check --all-files
prek run ruff-format --all-files
prek run pyrefly --all-files
uv run --group inference python ai/inference/heuristic/examples/batched_rank.py 100
```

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
