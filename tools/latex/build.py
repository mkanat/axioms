#!/usr/bin/env python3
"""Build clean LaTeX (.tex) and PDF (.pdf) versions of Markdown papers."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent.parent
TEMPLATE_PATH = TOOLS_DIR / "template.tex"
FILTER_PATH = TOOLS_DIR / "paper.lua"

DEFAULT_PAPERS = [
    REPO_ROOT / "space" / "relational_foundations_of_space.md",
    REPO_ROOT / "time" / "relational_foundations_of_observable_time.md",
    REPO_ROOT / "cryptography" / "relational_foundations_of_cryptography.md",
]


def detect_repo_blob_url() -> str:
    """Derive GitHub blob URL from git origin, falling back to mkanat/axioms."""
    default = "https://github.com/mkanat/axioms/blob/main"
    try:
        out = subprocess.check_output(
            ["git", "remote", "get-url", "origin"],
            cwd=REPO_ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        return default

    if out.startswith("git@github.com:"):
        out = "https://github.com/" + out[len("git@github.com:") :]
    out = out.removesuffix(".git")
    if out.startswith("https://github.com/"):
        return f"{out}/blob/main"
    return default


def convert_svgs(md_path: Path, *, force: bool = False) -> int:
    """Convert all SVG figures referenced in md_path into vector PDFs."""
    paper_dir = md_path.parent
    text = md_path.read_text(encoding="utf-8")
    svg_refs = sorted(set(re.findall(r"!\[[^\]]*\]\(([^)]+\.svg)\)", text)))
    if not svg_refs:
        return 0

    pdf_fig_dir = paper_dir / "figures" / "pdf"
    pdf_fig_dir.mkdir(parents=True, exist_ok=True)

    converted = 0
    for rel_svg in svg_refs:
        src = (paper_dir / rel_svg).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Referenced SVG not found: {src}")
        dst = pdf_fig_dir / (src.stem + ".pdf")
        if force or not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime:
            subprocess.run(
                ["rsvg-convert", "-f", "pdf", "-o", str(dst), str(src)],
                check=True,
            )
            converted += 1
    return converted


def build_paper(
    md_path: Path,
    *,
    tex_only: bool = False,
    force: bool = False,
    keep_aux: bool = False,
    repo_url: str | None = None,
) -> tuple[Path, Path | None]:
    """Generate .tex (and .pdf unless tex_only) for a single Markdown paper."""
    md_path = md_path.resolve()
    if not md_path.exists():
        raise FileNotFoundError(f"Paper not found: {md_path}")

    paper_dir = md_path.parent
    stem = md_path.stem
    tex_path = paper_dir / f"{stem}.tex"
    pdf_path = paper_dir / f"{stem}.pdf"

    n_svg = convert_svgs(md_path, force=force)
    if n_svg:
        print(f"  Converted {n_svg} SVG figure(s) to vector PDF.")

    render_tex(md_path, tex_path, repo_url=repo_url)
    print(f"  Wrote {tex_path.relative_to(REPO_ROOT)}")

    if tex_only:
        return tex_path, None

    if keep_aux:
        build_dir = paper_dir / ".latex-build"
        build_dir.mkdir(exist_ok=True)
        _compile_latex(tex_path, paper_dir, build_dir, pdf_path)
    else:
        with tempfile.TemporaryDirectory(prefix="axioms-latex-") as tmp:
            _compile_latex(tex_path, paper_dir, Path(tmp), pdf_path)

    pages = _pdf_page_count(pdf_path)
    page_note = f" ({pages} pages)" if pages else ""
    print(f"  Built {pdf_path.relative_to(REPO_ROOT)}{page_note}")
    return tex_path, pdf_path


def render_tex(md_path: Path, tex_path: Path, *, repo_url: str | None = None):
    """Convert the Markdown paper at md_path to LaTeX at tex_path."""
    md_path = md_path.resolve()
    try:
        paper_rel_dir = str(md_path.parent.relative_to(REPO_ROOT).as_posix())
    except ValueError:
        paper_rel_dir = ""

    blob_url = repo_url or detect_repo_blob_url()

    pandoc_cmd = [
        "pandoc",
        str(md_path),
        "--from=markdown+tex_math_dollars+raw_html",
        "--to=latex",
        "--standalone",
        "--wrap=none",
        f"--template={TEMPLATE_PATH}",
        f"--lua-filter={FILTER_PATH}",
        "-M",
        f"repo-url={blob_url}",
        "-M",
        f"paper-rel-dir={paper_rel_dir}",
        "-M",
        "fig-subdir=figures/pdf",
        "-o",
        str(tex_path),
    ]
    subprocess.run(pandoc_cmd, check=True)


def _compile_latex(tex_path: Path, cwd: Path, outdir: Path, final_pdf: Path) -> None:
    cmd = [
        "latexmk",
        "-xelatex",
        "-interaction=nonstopmode",
        "-halt-on-error",
        f"-outdir={outdir}",
        str(tex_path.name),
    ]
    result = subprocess.run(cmd, check=False, cwd=cwd, capture_output=True, text=True)
    if result.returncode != 0:
        print(result.stdout[-4000:], file=sys.stderr)
        print(result.stderr[-2000:], file=sys.stderr)
        raise subprocess.CalledProcessError(result.returncode, cmd)

    built_pdf = outdir / f"{tex_path.stem}.pdf"
    shutil.copy2(built_pdf, final_pdf)


def _pdf_page_count(pdf_path: Path) -> str | None:
    if not shutil.which("pdfinfo"):
        return None
    try:
        out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
        m = re.search(r"^Pages:\s+(\d+)", out, re.MULTILINE)
        return m.group(1) if m else None
    except subprocess.SubprocessError:
        return None


def main() -> int:
    """Build the papers named on the command line."""
    parser = argparse.ArgumentParser(
        description="Convert Relational Foundations Markdown papers to LaTeX and PDF."
    )
    parser.add_argument(
        "papers",
        nargs="*",
        type=Path,
        help="Path(s) to Markdown paper(s) to build.",
    )
    parser.add_argument(
        "--all",
        action="store_true",
        help="Build all three papers (space, time, cryptography).",
    )
    parser.add_argument(
        "--tex-only",
        action="store_true",
        help="Generate .tex (and converted vector figures) without compiling PDF.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-convert all SVG figures even if up to date.",
    )
    parser.add_argument(
        "--keep-aux",
        action="store_true",
        help="Keep LaTeX auxiliary files in <paper_dir>/.latex-build/ for debugging.",
    )
    args = parser.parse_args()

    targets = list(DEFAULT_PAPERS) if args.all else list(args.papers)
    if not targets:
        parser.error("Provide at least one paper path, or pass --all.")

    for target in targets:
        print(f"Building {target}...")
        build_paper(
            target,
            tex_only=args.tex_only,
            force=args.force,
            keep_aux=args.keep_aux,
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
