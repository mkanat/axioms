#!/usr/bin/env python3
"""Build clean LaTeX (.tex) and PDF (.pdf) versions of Markdown papers."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from contextlib import contextmanager
from functools import cache
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from collections.abc import Generator

TOOLS_DIR = Path(__file__).resolve().parent
REPO_ROOT = TOOLS_DIR.parent.parent
TEMPLATE_PATH = TOOLS_DIR / "template.tex"
FILTER_PATH = TOOLS_DIR / "paper.lua"
DEFAULT_REPO_BLOB_URL = "https://github.com/mkanat/axioms/blob/main"

SVG_REF_RE = re.compile(r"!\[[^\]]*\]\(([^)]+\.svg)\)")
GRAPHICS_RE = re.compile(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}")
PDF_PAGES_RE = re.compile(r"^Pages:\s+(\d+)", re.MULTILINE)

DEFAULT_PAPERS: tuple[Path, ...] = (
    REPO_ROOT / "space" / "space_from_reason_alone.md",
    REPO_ROOT / "space" / "formalized.md",
    REPO_ROOT / "space" / "archived" / "relational_foundations_of_space.md",
    REPO_ROOT / "proof" / "proof_from_reason_alone.md",
    REPO_ROOT / "time" / "relational_foundations_of_observable_time.md",
    REPO_ROOT / "physics" / "gravity_from_similarity.md",
    REPO_ROOT / "math" / "mathematics_from_creation.md",
    REPO_ROOT / "math" / "addition_of_differences.md",
    REPO_ROOT / "math" / "golden_ratio.md",
    REPO_ROOT / "math" / "seven_geometry_questions.md",
    REPO_ROOT / "math" / "dimensional_independence.md",
    REPO_ROOT / "math" / "what_the_axioms_supply.md",
    REPO_ROOT / "math" / "why_induction_works.md",
    REPO_ROOT / "math" / "arithmetic_proofs.md",
    REPO_ROOT / "math" / "finite_membership.md",
    REPO_ROOT / "math" / "analysis_by_finite_requests.md",
    REPO_ROOT / "math" / "signed_quantities.md",
    REPO_ROOT / "math" / "limits_of_increasing_sequences.md",
    REPO_ROOT / "math" / "what_classical_proofs_give.md",
    REPO_ROOT / "math" / "what_arithmetic_can_ask.md",
    REPO_ROOT / "math" / "truth_and_proof.md",
    REPO_ROOT / "math" / "quantifying_over_written_questions.md",
    REPO_ROOT / "math" / "a_question_about_truth.md",
    REPO_ROOT / "math" / "what_changes_at_infinity.md",
    REPO_ROOT / "math" / "when_is_search_bounded.md",
    REPO_ROOT / "math" / "possible_answers.md",
    REPO_ROOT / "math" / "finite_records.md",
    REPO_ROOT / "math" / "when_two_completions_are_possible.md",
    REPO_ROOT / "math" / "the_real_line_from_possible_answers.md",
    REPO_ROOT / "math" / "what_one_system_can_describe.md",
    REPO_ROOT / "math" / "quantifying_over_possible_systems.md",
    REPO_ROOT / "math" / "the_requirements_of_a_mathematical_problem.md",
    REPO_ROOT / "math" / "arithmetic_tensor_geometry.md",
    REPO_ROOT / "computation" / "computation_on_a_line.md",
    REPO_ROOT / "computation" / "formalized.md",
    REPO_ROOT / "computation" / "reading_and_writing_collections.md",
    REPO_ROOT / "computation" / "minimal_computation.md",
    REPO_ROOT / "computation" / "finite_evidence_and_computation.md",
    REPO_ROOT / "computation" / "how_far_must_a_rule_look.md",
    REPO_ROOT / "computation" / "which_programs_name_a_number.md",
    REPO_ROOT / "computation" / "searching_without_a_prepared_table.md",
    REPO_ROOT / "computer" / "computer_on_a_line.md",
    REPO_ROOT / "computer" / "formalized.md",
    REPO_ROOT / "complexity" / "algorithm" / "the_cost_of_an_algorithm.md",
    REPO_ROOT / "complexity" / "minimality" / "what_is_minimal_about_computation.md",
    REPO_ROOT / "complexity" / "description" / "how_much_can_a_prescription_save.md",
    REPO_ROOT
    / "complexity"
    / "computer"
    / "the_cost_of_running_a_program_on_a_computer.md",
    REPO_ROOT / "complexity" / "query" / "the_cost_of_a_question.md",
    REPO_ROOT / "complexity" / "bounds" / "how_to_find_bounds.md",
    REPO_ROOT / "complexity" / "gcd" / "gcd_by_linear_comparisons.md",
    REPO_ROOT / "complexity" / "gcd" / "the_computational_complexity_of_gcd.md",
    REPO_ROOT / "complexity" / "gcd" / "the_cost_of_finding_the_gcd.md",
    REPO_ROOT / "complexity" / "partition" / "the_cost_of_dividing_a_line.md",
    REPO_ROOT
    / "complexity"
    / "relationships"
    / "the_costs_of_construction_execution_and_verification.md",
    REPO_ROOT / "complexity" / "representation" / "the_cost_of_representation.md",
    REPO_ROOT / "complexity" / "knowing" / "the_cost_of_knowing_what_must_be_true.md",
    REPO_ROOT / "complexity" / "comparability" / "one_wrong_answer_sheet.md",
    REPO_ROOT / "complexity" / "comparability" / "sparse_oracles.md",
    REPO_ROOT / "complexity" / "comparability" / "sparse_parity.md",
    REPO_ROOT / "complexity" / "codes" / "two_layers.md",
    REPO_ROOT / "complexity" / "comparability" / "logarithmic_queries.md",
    REPO_ROOT / "complexity" / "comparability" / "sparse_decision_trees.md",
    REPO_ROOT / "complexity" / "comparability" / "sparse_thresholds.md",
    REPO_ROOT / "complexity" / "comparability" / "instance_compression.md",
    REPO_ROOT / "complexity" / "comparability" / "sat_bits.md",
    REPO_ROOT / "complexity" / "clique" / "edge_bits.md",
    REPO_ROOT / "complexity" / "clique" / "unlabeled_graphs.md",
    REPO_ROOT / "complexity" / "clique" / "hundred_vertices.md",
    REPO_ROOT / "complexity" / "clique" / "adaptive_graphs.md",
    REPO_ROOT / "complexity" / "clique" / "graph_symmetry.md",
    REPO_ROOT / "complexity" / "clique" / "clique_savings.md",
    REPO_ROOT / "complexity" / "clique" / "randomized_compression.md",
    REPO_ROOT / "complexity" / "comparability" / "finding_short_proofs.md",
    REPO_ROOT / "complexity" / "comparability" / "short_or_long_resolution.md",
    REPO_ROOT / "complexity" / "comparability" / "small_unsatisfiable_cores.md",
    REPO_ROOT / "complexity" / "comparability" / "shortening_a_given_proof.md",
    REPO_ROOT / "complexity" / "comparability" / "estimating_resolution_width.md",
    REPO_ROOT / "complexity" / "comparability" / "resolution_storage.md",
    REPO_ROOT / "complexity" / "comparability" / "proof_length_bits.md",
    REPO_ROOT / "complexity" / "comparability" / "independent_proof_search.md",
    REPO_ROOT / "complexity" / "comparability" / "one_qubit_short.md",
    REPO_ROOT / "complexity" / "comparability" / "one_entry_per_length.md",
    REPO_ROOT / "complexity" / "comparability" / "simulating_sparse_quantum_queries.md",
    REPO_ROOT / "complexity" / "comparability" / "linear_advice.md",
    REPO_ROOT / "complexity" / "isolation" / "witness_isolation_and_sat_circuits.md",
    REPO_ROOT / "complexity" / "clique" / "negations_for_clique.md",
    REPO_ROOT / "complexity" / "clique" / "split_symbols.md",
    REPO_ROOT / "complexity" / "clique" / "smaller_cliques.md",
    REPO_ROOT / "complexity" / "clique" / "large_fan_in.md",
    REPO_ROOT / "complexity" / "shifts" / "approximating_a_cyclic_shift.md",
    REPO_ROOT
    / "complexity"
    / "multiplication"
    / "polynomial_evaluation_on_random_inputs.md",
    REPO_ROOT / "cryptography" / "cryptography_from_reason_alone.md",
    REPO_ROOT / "cryptography" / "formalized.md",
    REPO_ROOT
    / "cryptography"
    / "archived"
    / "relational_foundations_of_cryptography.md",
)


def _display_path(path: Path) -> Path:
    try:
        return path.relative_to(REPO_ROOT)
    except ValueError:
        return path


@cache
def detect_repo_blob_url() -> str:
    """Derive GitHub blob URL from git origin, falling back to mkanat/axioms."""
    try:
        out = subprocess.check_output(
            ["git", "remote", "get-url", "origin"],
            cwd=REPO_ROOT,
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.SubprocessError, FileNotFoundError):
        return DEFAULT_REPO_BLOB_URL

    if out.startswith("git@github.com:"):
        out = "https://github.com/" + out.removeprefix("git@github.com:")
    out = out.removesuffix(".git")
    if out.startswith("https://github.com/"):
        return f"{out}/blob/main"
    return DEFAULT_REPO_BLOB_URL


def convert_svgs(
    md_path: Path, *, force: bool = False, output_dir: Path | None = None
) -> int:
    """Convert all SVG figures referenced in md_path into vector PDFs."""
    paper_dir = md_path.parent
    text = md_path.read_text(encoding="utf-8")
    svg_refs = sorted({match.group(1) for match in SVG_REF_RE.finditer(text)})
    if not svg_refs:
        return 0

    pdf_fig_dir = output_dir or paper_dir / "figures" / "pdf"
    pdf_fig_dir.mkdir(parents=True, exist_ok=True)

    converted = 0
    for rel_svg in svg_refs:
        src = (paper_dir / rel_svg).resolve()
        if not src.exists():
            raise FileNotFoundError(f"Referenced SVG not found: {src}")
        dst = pdf_fig_dir / f"{src.stem}.pdf"
        if force or not dst.exists() or src.stat().st_mtime > dst.stat().st_mtime:
            subprocess.run(
                ["rsvg-convert", "-f", "pdf", "-o", str(dst), str(src)],
                check=True,
            )
            converted += 1
    return converted


def render_tex(md_path: Path, tex_path: Path, *, hexagon: bool = False) -> bool:
    """Render Markdown to LaTeX and report whether the file changed."""
    md_path = md_path.resolve()
    try:
        paper_rel_dir = md_path.parent.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        paper_rel_dir = ""

    tex = subprocess.check_output(
        [
            "pandoc",
            str(md_path),
            "--from=markdown+tex_math_dollars+raw_html",
            "--to=latex",
            "--standalone",
            *(["-V", f"hexagon={md_path.stem}"] if hexagon else []),
            "--wrap=none",
            f"--template={TEMPLATE_PATH}",
            f"--lua-filter={FILTER_PATH}",
            "-M",
            f"repo-url={detect_repo_blob_url()}",
            "-M",
            f"paper-rel-dir={paper_rel_dir}",
            "-M",
            "fig-subdir=." if hexagon else "fig-subdir=figures/pdf",
        ],
    )
    if tex_path.is_file() and tex_path.read_bytes() == tex:
        return False
    tex_path.write_bytes(tex)
    return True


def _pdf_is_current(tex_path: Path, pdf_path: Path) -> bool:
    """Check the actual LaTeX inputs, including figures built by --tex-only."""
    if not pdf_path.is_file():
        return False
    built = pdf_path.stat().st_mtime_ns
    if tex_path.stat().st_mtime_ns > built:
        return False
    for match in GRAPHICS_RE.finditer(tex_path.read_text(encoding="utf-8")):
        figure = tex_path.parent / match.group(1)
        if not figure.is_file() or figure.stat().st_mtime_ns > built:
            return False
    return True


@contextmanager
def _latex_build_dir(paper_dir: Path, *, keep_aux: bool) -> Generator[Path]:
    if keep_aux:
        outdir = paper_dir / ".latex-build"
        outdir.mkdir(exist_ok=True)
        yield outdir
    else:
        with tempfile.TemporaryDirectory(prefix="axioms-latex-") as tmp:
            yield Path(tmp)


def _compile_latex(
    tex_path: Path,
    pdf_path: Path,
    *,
    keep_aux: bool,
    pdflatex: bool = False,
    force: bool = False,
) -> None:
    with _latex_build_dir(tex_path.parent, keep_aux=keep_aux) as outdir:
        cmd = [
            "latexmk",
            *(["-pdf", "-Werror"] if pdflatex else ["-xelatex"]),
            *(["-g"] if force else []),
            "-interaction=nonstopmode",
            "-halt-on-error",
            f"-outdir={outdir}",
            tex_path.name,
        ]
        result = subprocess.run(
            cmd,
            check=False,
            cwd=tex_path.parent,
            capture_output=True,
            text=True,
            errors="replace",
        )
        if result.returncode != 0:
            print(result.stdout[-4000:], file=sys.stderr)
            print(result.stderr[-2000:], file=sys.stderr)
            raise subprocess.CalledProcessError(result.returncode, cmd)

        shutil.copy2(outdir / f"{tex_path.stem}.pdf", pdf_path)


def _pdf_page_count(pdf_path: Path) -> str | None:
    try:
        out = subprocess.check_output(["pdfinfo", str(pdf_path)], text=True)
    except (subprocess.SubprocessError, OSError):
        return None
    match = PDF_PAGES_RE.search(out)
    return match.group(1) if match else None


def build_paper(
    md_path: Path,
    *,
    tex_only: bool = False,
    force: bool = False,
    keep_aux: bool = False,
) -> None:
    """Generate .tex (and .pdf unless tex_only) for a single Markdown paper."""
    md_path = md_path.resolve()
    if not md_path.exists():
        raise FileNotFoundError(f"Paper not found: {md_path}")

    tex_path = md_path.with_suffix(".tex")
    pdf_path = md_path.with_suffix(".pdf")

    n_svg = convert_svgs(md_path, force=force)
    if n_svg:
        print(f"  Converted {n_svg} SVG figure(s) to vector PDF.")

    if render_tex(md_path, tex_path):
        print(f"  Wrote {_display_path(tex_path)}")
    else:
        print(f"  Up to date: {_display_path(tex_path)}")

    if tex_only:
        return

    # With --keep-aux, let latexmk maintain its own incremental build directory.
    if not force and not keep_aux and _pdf_is_current(tex_path, pdf_path):
        print(f"  Up to date: {_display_path(pdf_path)}")
        return

    _compile_latex(tex_path, pdf_path, keep_aux=keep_aux, force=force)
    pages = _pdf_page_count(pdf_path)
    page_note = f" ({pages} pages)" if pages else ""
    print(f"  Built {_display_path(pdf_path)}{page_note}")


SPACE_PAPERS = ("space_from_reason_alone", "formalized")


def _combined_links(parts: dict[str, str]) -> None:
    """Scope local labels and resolve cross-paper Markdown fragments to PDF links."""
    targets = {}
    for stem, body in parts.items():
        for label in re.findall(r"\\label\{([^}]+)\}", body):
            targets[(stem, label.replace(".", ""))] = f"{stem}:{label}"
        parts[stem] = body.replace(r"\label{", rf"\label{{{stem}:").replace(
            r"\hyperref[", rf"\hyperref[{stem}:"
        )

    prefix = re.escape(detect_repo_blob_url() + "/space/")
    link = re.compile(
        r"\\href\{" + prefix + r"(" + "|".join(parts) + r")\.md(?:\\#([^}]+))?\}"
    )

    def internal(match: re.Match[str]) -> str:
        stem, anchor = match.groups()
        label = f"{stem}:title"
        if anchor:
            # GitHub retains a leading section number that Pandoc omits.
            key = re.sub(r"^\d+-", "", anchor)
            label = targets.get((stem, anchor), targets.get((stem, key), ""))
            if not label:
                raise ValueError(f"Unknown section {anchor} in {stem}")
        return rf"\hyperref[{label}]"

    for stem, body in parts.items():
        parts[stem] = link.sub(internal, body)


def _hexagon_bibliography(parts: dict[str, str]) -> None:
    """Turn the Markdown bibliography and resolved cross-paper links into citations."""
    entry = re.compile(r"\\item \\phantomsection\\label\{formalized:(ref-[^}]+)\}")
    link = re.compile(r"\\hyperref\[formalized:(ref-[^\]]+)\]")
    before, start, rest = parts["formalized"].partition(r"\begin{reflist}")
    refs, end, after = rest.partition(r"\end{reflist}")
    keys = entry.findall(refs)
    if not start or not end or not keys or len(keys) != refs.count(r"\item "):
        raise ValueError("Expected one reference key per bibliography entry")
    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate bibliography key")
    cited = {key for body in parts.values() for key in link.findall(body)}
    if missing := cited.difference(keys):
        raise ValueError(f"Unknown bibliography keys: {sorted(missing)}")
    parts["formalized"] = (
        before
        + rf"\begin{{thebibliography}}{{{len(keys)}}}"
        + entry.sub(r"\\bibitem{\1} ", refs)
        + r"\end{thebibliography}"
        + after
    )
    for stem, body in parts.items():
        parts[stem] = link.sub(r"\\workcite{\1}", body)


def _hexagon_sources(directory: Path) -> None:
    """Render the two papers from Markdown without touching the XeLaTeX builds."""
    space = REPO_ROOT / "space"
    parts = {}
    root = []
    for stem in SPACE_PAPERS:
        tex = directory / f"{stem}.tex"
        md = space / f"{stem}.md"
        convert_svgs(md, output_dir=directory)
        render_tex(md, tex, hexagon=True)
        preamble, body = tex.read_text(encoding="utf-8").split(r"\begin{document}")
        if not root:
            root.extend([preamble, r"\begin{document}"])
        root.append(rf"\input{{{stem}.tex}}")
        parts[stem] = body.split(r"\end{document}")[0]
    _combined_links(parts)
    _hexagon_bibliography(parts)
    root.append(r"\end{document}")
    (directory / "main.tex").write_text("\n".join(root) + "\n", encoding="utf-8")
    for stem, body in parts.items():
        (directory / f"{stem}.tex").write_text(body, encoding="utf-8")


def build_hexagon() -> None:
    """Package a single pdfLaTeX root and compile only the archived sources."""
    output = REPO_ROOT / "tmp" / "hexagon"
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="hexagon-") as tmp:
        work = Path(tmp)
        sources = work / "sources"
        sources.mkdir()
        _hexagon_sources(sources)
        archive = work / "space.zip"
        with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED) as bundle:
            for file in sorted(sources.rglob("*")):
                if file.is_file():
                    bundle.write(file, file.relative_to(sources))
        size = archive.stat().st_size
        with zipfile.ZipFile(archive) as bundle:
            expanded = sum(item.file_size for item in bundle.infolist())
            if size > 100 * 1024**2 or size + expanded > 250 * 1024**2:
                raise ValueError("Source archive exceeds Hexagon upload limits")
            bundle.extractall(work / "check")
        pdf = work / "space.pdf"
        _compile_latex(work / "check" / "main.tex", pdf, keep_aux=False, pdflatex=True)
        upload = output / "upload"
        shutil.copytree(sources, upload, dirs_exist_ok=True)
        print(f"Wrote individual upload files to {_display_path(upload)}")
        for artifact in (archive, pdf):
            shutil.copy2(artifact, output)
            print(f"Wrote {_display_path(output / artifact.name)}")


def main() -> int:
    """Build the papers named on the command line."""
    parser = argparse.ArgumentParser(
        description="Convert Markdown papers to LaTeX and PDF."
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
        help="Build all papers, including the space formalization and archived paper.",
    )
    parser.add_argument(
        "--tex-only",
        action="store_true",
        help="Generate .tex (and converted vector figures) without compiling PDF.",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Re-convert all SVG figures and recompile the PDF even if up to date.",
    )
    parser.add_argument(
        "--keep-aux",
        action="store_true",
        help="Keep LaTeX auxiliary files in <paper_dir>/.latex-build/ for debugging.",
    )
    parser.add_argument(
        "--hexagon",
        action="store_true",
        help="Build the combined space upload files, ZIP and preview PDF in tmp/hexagon.",
    )
    args = parser.parse_args()
    if args.hexagon:
        if args.papers or args.all or args.tex_only or args.force or args.keep_aux:
            parser.error("--hexagon is a standalone build target")
        build_hexagon()
        return 0

    targets = DEFAULT_PAPERS if args.all else tuple(args.papers)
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
