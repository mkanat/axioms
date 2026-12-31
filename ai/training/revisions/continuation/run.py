"""Reproduce a comparison from the paired-lead tables, one stage at a time."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.revisions.continuation import graph, masked, novel, origins, summary
from ai.training.revisions.continuation.prepare import HERE, ROOT, prepare
from ai.training.revisions.continuation.strata import external_rows, labels, spellings


def compile_cpp(folder: Path, program: str) -> Path:
    """Keep all generated programs under the requested scratch directory."""
    dest = folder / "bin"
    dest.mkdir(parents=True, exist_ok=True)
    target = dest / program
    with TemporaryDirectory(dir=dest) as tmp:
        out = Path(tmp) / "scratch"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                HERE / (program + ".cpp"),
                "-o",
                out,
            ],
            check=True,
        )
        out.replace(target)
    return target


def train(root: Path, *, quiet: bool = False) -> None:
    """Materialize observations before taking any questions."""
    folder = root / "train"
    for program in ("index", "observe"):
        subprocess.run(
            [compile_cpp(root, program), folder], check=True, capture_output=quiet
        )


def issue(root: Path, split: str) -> None:
    """Use the same frozen training tables for all the held-out writings."""
    questions = root / split
    dest = questions / "written"
    dest.mkdir(exist_ok=True)
    for program, output in (("issue", dest), ("propose", dest / "proposals")):
        subprocess.run(
            [compile_cpp(root, program), root / "train", questions, output], check=True
        )


def unknowns(root: Path, split: str) -> None:
    """Issue separate comparisons for absent training spellings."""
    subprocess.run(
        [compile_cpp(root, "mask"), root / "train", root / split], check=True
    )


def drafts(root: Path, split: str) -> None:
    """Run the writer on its own continuations before reading any scores."""
    origins.issue(root / split)
    subprocess.run(
        [compile_cpp(root, "feedback"), root / "train", root / split], check=True
    )


def score(root: Path, split: str) -> None:
    """Run exposure checks and evaluate the issued files."""
    query = root / split
    output = query / "results"
    output.mkdir(exist_ok=True)
    labels(query)
    spellings(query)
    for name in ("screen", "letters"):
        subprocess.run([compile_cpp(root, name), root / "train", query], check=True)
    subprocess.run([compile_cpp(root, "score"), query, output], check=True)
    graph.report(query)
    masked.report(query)
    novel.report(query)
    origins.report(query)
    summary.report(query)
    for name in ("rename", "long"):
        with (output / f"{name}.tsv").open("wb") as output_file:
            subprocess.run(
                [compile_cpp(root, name), root / "train", query],
                check=True,
                stdout=output_file,
            )


def external(root: Path, split: str) -> None:
    """Compare with full prose ballots separately after writing."""
    path = root / split
    external_rows(path)
    with (path / "results" / "external.tsv").open("wb") as stream:
        subprocess.run(
            [compile_cpp(root, "external"), path, ROOT.parent.parent],
            check=True,
            stdout=stream,
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "action",
        choices=("train", "issue", "pilot", "drafts", "score", "external", "unknowns"),
    )
    parser.add_argument("--split", choices=("dev", "test"), default="dev")
    args = parser.parse_args()
    if args.action == "pilot":
        prepare("pilot")
        train(ROOT / "pilot")
        issue(ROOT / "pilot", "dev")
        unknowns(ROOT / "pilot", "dev")
        drafts(ROOT / "pilot", "dev")
        score(ROOT / "pilot", "dev")
    elif args.action == "train":
        train(ROOT)
    else:
        {
            "issue": issue,
            "unknowns": unknowns,
            "drafts": drafts,
            "score": score,
            "external": external,
        }[args.action](ROOT, args.split)
