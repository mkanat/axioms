#!/usr/bin/env python3
"""Build clean LaTeX (.tex) and PDF (.pdf) versions of Markdown papers."""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import tempfile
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
PDF_PAGES_RE = re.compile(r"^Pages:\s+(\d+)", re.MULTILINE)

DEFAULT_PAPERS: tuple[Path, ...] = (
    REPO_ROOT / "space" / "space_from_reason_alone.md",
    REPO_ROOT / "space" / "formalized.md",
    REPO_ROOT / "space" / "archived" / "relational_foundations_of_space.md",
    REPO_ROOT / "proof" / "proof_from_reason_alone.md",
    REPO_ROOT / "time" / "relational_foundations_of_observable_time.md",
    REPO_ROOT / "math" / "mathematics_from_creation.md",
    REPO_ROOT / "math" / "what_the_axioms_supply.md",
    REPO_ROOT / "math" / "why_induction_works.md",
    REPO_ROOT / "math" / "arithmetic_proofs.md",
    REPO_ROOT / "math" / "reading_and_writing_collections.md",
    REPO_ROOT / "math" / "finite_membership.md",
    REPO_ROOT / "math" / "how_far_must_a_rule_look.md",
    REPO_ROOT / "math" / "analysis_by_finite_requests.md",
    REPO_ROOT / "math" / "signed_quantities.md",
    REPO_ROOT / "math" / "finite_evidence_and_computation.md",
    REPO_ROOT / "math" / "limits_of_increasing_sequences.md",
    REPO_ROOT / "math" / "what_classical_proofs_give.md",
    REPO_ROOT / "math" / "what_arithmetic_can_ask.md",
    REPO_ROOT / "math" / "truth_and_proof.md",
    REPO_ROOT / "math" / "which_programs_name_a_number.md",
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
    REPO_ROOT / "math" / "searching_without_a_prepared_table.md",
    REPO_ROOT / "math" / "the_requirements_of_a_mathematical_problem.md",
    REPO_ROOT / "math" / "arithmetic_tensor_geometry.md",
    REPO_ROOT / "zfc" / "a_zfc_representation_for_space_from_reason_alone.md",
    REPO_ROOT / "zfc" / "support" / "choosing_presentations.md",
    REPO_ROOT / "zfc" / "support" / "combining_power_set_and_separation.md",
    REPO_ROOT / "zfc" / "support" / "repeating_collections_without_arithmetic.md",
    REPO_ROOT / "zfc" / "support" / "the_greatest_member_under_selection.md",
    REPO_ROOT / "zfc" / "support" / "every_other_collection.md",
    REPO_ROOT / "zfc" / "support" / "reading_the_participant.md",
    REPO_ROOT / "zfc" / "support" / "matching_two_collections.md",
    REPO_ROOT / "zfc" / "support" / "questions_about_whole_collections.md",
    REPO_ROOT / "zfc" / "support" / "what_the_representation_adds.md",
    REPO_ROOT / "zfc" / "support" / "membership_before_writings.md",
    REPO_ROOT / "zfc" / "support" / "one_formula_for_membership.md",
    REPO_ROOT / "zfc" / "support" / "the_questions_about_a_collection.md",
    REPO_ROOT / "zfc" / "support" / "when_a_family_answers.md",
    REPO_ROOT / "zfc" / "support" / "all_questions_on_the_base.md",
    REPO_ROOT / "zfc" / "support" / "removing_members_at_every_level.md",
    REPO_ROOT / "zfc" / "support" / "when_the_whole_domain_becomes_the_base.md",
    REPO_ROOT / "zfc" / "support" / "all_pairs_from_a_family.md",
    REPO_ROOT / "zfc" / "support" / "what_a_choice_on_pairs_reveals.md",
    REPO_ROOT / "zfc" / "support" / "choosing_without_ranking_representatives.md",
    REPO_ROOT / "zfc" / "support" / "answers_that_survive_finite_changes.md",
    REPO_ROOT / "zfc" / "support" / "questions_about_subsets.md",
    REPO_ROOT / "zfc" / "support" / "collecting_ordered_pairs.md",
    REPO_ROOT / "zfc" / "support" / "reading_both_coordinates.md",
    REPO_ROOT / "zfc" / "support" / "questions_with_any_family_as_a_parameter.md",
    REPO_ROOT / "zfc" / "support" / "families_without_individual_definitions.md",
    REPO_ROOT / "zfc" / "support" / "leaving_out_a_column.md",
    REPO_ROOT / "zfc" / "unworkable" / "sets_from_possible_answers.md",
    REPO_ROOT / "zfc" / "unworkable" / "power_sets_from_possible_answers.md",
    REPO_ROOT / "zfc" / "unworkable" / "limits_of_proofs_about_possible_answers.md",
    REPO_ROOT / "zfc" / "unworkable" / "writing_the_space_axioms.md",
    REPO_ROOT / "zfc" / "unworkable" / "a_finite_proof_of_infinity.md",
    REPO_ROOT / "zfc" / "unworkable" / "a_model_for_the_proof_rules.md",
    REPO_ROOT / "zfc" / "unworkable" / "recursion_in_a_proposed_interpretation.md",
    REPO_ROOT / "zfc" / "unworkable" / "inspecting_the_proof_rules_from_within.md",
    REPO_ROOT / "zfc" / "unworkable" / "translating_set_axioms.md",
    REPO_ROOT / "zfc" / "unworkable" / "a_finite_obstruction_to_interpreting_zfc.md",
    REPO_ROOT / "zfc" / "unworkable" / "the_observer_and_the_empty_set.md",
    REPO_ROOT / "zfc" / "unworkable" / "change_and_the_proof_rules.md",
    REPO_ROOT / "zfc" / "unworkable" / "comparing_two_patterns.md",
    REPO_ROOT / "zfc" / "unworkable" / "comparing_families_of_rules.md",
    REPO_ROOT / "zfc" / "unworkable" / "checking_a_set_theory_proof.md",
    REPO_ROOT / "zfc" / "unworkable" / "one_interpretation_on_finite_writings.md",
    REPO_ROOT / "zfc" / "unworkable" / "choosing_from_two_sets.md",
    REPO_ROOT / "zfc" / "unworkable" / "reading_membership_from_finite_names.md",
    REPO_ROOT / "zfc" / "unworkable" / "what_finite_collections_can_generate.md",
    REPO_ROOT / "zfc" / "unworkable" / "a_system_of_answers_for_every_pattern.md",
    REPO_ROOT / "zfc" / "unworkable" / "foundation_and_a_finite_record.md",
    REPO_ROOT / "zfc" / "unworkable" / "positive_evidence_for_membership.md",
    REPO_ROOT / "zfc" / "unworkable" / "answers_that_eventually_settle.md",
    REPO_ROOT / "zfc" / "unworkable" / "keeping_all_the_old_answers.md",
    REPO_ROOT / "zfc" / "unworkable" / "one_scheme_for_separation_and_replacement.md",
    REPO_ROOT / "zfc" / "unworkable" / "one_comparison_of_three_infinite_patterns.md",
    REPO_ROOT / "zfc" / "unworkable" / "what_a_finite_rule_can_settle.md",
    REPO_ROOT / "zfc" / "unworkable" / "one_representative_of_each_answer_pattern.md",
    REPO_ROOT / "zfc" / "unworkable" / "proofs_with_families_at_every_finite_level.md",
    REPO_ROOT
    / "zfc"
    / "unworkable"
    / "which_substitutions_could_give_a_contradiction.md",
    REPO_ROOT / "zfc" / "unworkable" / "what_remains_when_we_erase_the_names.md",
    REPO_ROOT / "zfc" / "unworkable" / "one_power_set_for_all_the_trials.md",
    REPO_ROOT / "zfc" / "unworkable" / "which_parts_of_a_power_set_can_we_recover.md",
    REPO_ROOT / "zfc" / "unworkable" / "every_group_containing_the_chair.md",
    REPO_ROOT / "zfc" / "unworkable" / "leaving_out_one_object.md",
    REPO_ROOT / "zfc" / "unworkable" / "leaving_out_a_collection.md",
    REPO_ROOT / "zfc" / "unworkable" / "finite_witnesses_for_groups.md",
    REPO_ROOT / "zfc" / "unworkable" / "membership_by_regrouping.md",
    REPO_ROOT / "zfc" / "unworkable" / "can_any_system_of_answers_work.md",
    REPO_ROOT / "computation" / "computation_on_a_line.md",
    REPO_ROOT / "computation" / "formalized.md",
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


def convert_svgs(md_path: Path, *, force: bool = False) -> int:
    """Convert all SVG figures referenced in md_path into vector PDFs."""
    paper_dir = md_path.parent
    text = md_path.read_text(encoding="utf-8")
    svg_refs = sorted({match.group(1) for match in SVG_REF_RE.finditer(text)})
    if not svg_refs:
        return 0

    pdf_fig_dir = paper_dir / "figures" / "pdf"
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


def render_tex(md_path: Path, tex_path: Path) -> None:
    """Convert the Markdown paper at md_path to LaTeX at tex_path."""
    md_path = md_path.resolve()
    try:
        paper_rel_dir = md_path.parent.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        paper_rel_dir = ""

    subprocess.run(
        [
            "pandoc",
            str(md_path),
            "--from=markdown+tex_math_dollars+raw_html",
            "--to=latex",
            "--standalone",
            "--wrap=none",
            f"--template={TEMPLATE_PATH}",
            f"--lua-filter={FILTER_PATH}",
            "-M",
            f"repo-url={detect_repo_blob_url()}",
            "-M",
            f"paper-rel-dir={paper_rel_dir}",
            "-M",
            "fig-subdir=figures/pdf",
            "-o",
            str(tex_path),
        ],
        check=True,
    )


@contextmanager
def _latex_build_dir(paper_dir: Path, *, keep_aux: bool) -> Generator[Path]:
    if keep_aux:
        outdir = paper_dir / ".latex-build"
        outdir.mkdir(exist_ok=True)
        yield outdir
    else:
        with tempfile.TemporaryDirectory(prefix="axioms-latex-") as tmp:
            yield Path(tmp)


def _compile_latex(tex_path: Path, pdf_path: Path, *, keep_aux: bool) -> None:
    with _latex_build_dir(tex_path.parent, keep_aux=keep_aux) as outdir:
        cmd = [
            "latexmk",
            "-xelatex",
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

    render_tex(md_path, tex_path)
    print(f"  Wrote {_display_path(tex_path)}")

    if tex_only:
        return

    _compile_latex(tex_path, pdf_path, keep_aux=keep_aux)
    pages = _pdf_page_count(pdf_path)
    page_note = f" ({pages} pages)" if pages else ""
    print(f"  Built {_display_path(pdf_path)}{page_note}")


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
        help="Re-convert all SVG figures even if up to date.",
    )
    parser.add_argument(
        "--keep-aux",
        action="store_true",
        help="Keep LaTeX auxiliary files in <paper_dir>/.latex-build/ for debugging.",
    )
    args = parser.parse_args()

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
