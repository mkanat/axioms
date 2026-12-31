"""Write alternative English continuations from a file of supplied training pairs."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

from ai.training.corpus.editions.lookup import DEST

HERE = Path(__file__).parent
TOP = DEST / "unpaired"
OUT = TOP / "write"
COHORT = TOP / "cohort"
FIELDS = ("k", "origin_a", "origin_b", "strong_first", "strong_steps", "strong_changes")
WRITERS = ("strong", "seed", "limited", "copy", "align", "loose", "pivot")
HEADER = "\t".join((*FIELDS, *WRITERS)) + "\n"


def compile_program(out: Path = OUT, *, source: Path = HERE / "program.cpp") -> Path:
    """Build a single executable shared by all conditions."""
    out.mkdir(exist_ok=True, parents=True)
    exe = out / "program"
    with TemporaryDirectory(dir=out) as tmp:
        staged = Path(tmp) / exe.name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                source,
                "-o",
                staged,
            ],
            check=True,
        )
        staged.replace(exe)
    return exe


@dataclass(frozen=True)
class Job:
    """A single cohort of queries shared between all selected conditions."""

    direction: str
    root: Path
    out: Path
    conditions: tuple[str, ...]

    @property
    def requests(self) -> Path:
        """Use the same unlabelled requests for every condition."""
        return self.root / "requests.tsv"

    def train(self, name: str) -> Path:
        """Locate the sole source of evidence for all changes."""
        return self.root / "pairs" / (name + ".tsv")

    def ledger(self, name: str) -> Path:
        """Keep a separate file for each procedure defining training pairs."""
        return self.out / (name + ".tsv")


def safe(name: str) -> bool:
    """Reject separators and reserved directory names."""
    return bool(name) and name not in {".", ".."} and Path(name).name == name


def arguments(doc: str | None, *, scoring: bool = False) -> tuple[Job, str]:
    """Name either an existing cohort or a directory with the same layout."""
    parser = argparse.ArgumentParser(description=doc)
    parser.add_argument("direction")
    parser.add_argument("conditions", nargs="*")
    parser.add_argument(
        "--cohort", type=Path, help="folder containing requests.tsv for this direction"
    )
    parser.add_argument("--out", type=Path, help="output folder for this direction")
    if scoring:
        parser.add_argument(
            "--focus", default="second", help="condition for paired gains and losses"
        )
    ns = parser.parse_args()
    if not safe(ns.direction):
        parser.error("Expected a direction name")
    root = ns.cohort or COHORT / ns.direction
    out = ns.out or OUT / ns.direction
    names = tuple(
        ns.conditions or sorted(f.stem for f in (root / "pairs").glob("*.tsv"))
    )
    if (
        not names
        or len(set(names)) != len(names)
        or any(not safe(n) or n in {"by_book", "paired"} for n in names)
    ):
        parser.error("Expected one or more distinct condition names")
    if scoring and ns.focus not in names:
        parser.error("Expected the focused condition among those named")
    return Job(ns.direction, root, out, names), ns.focus if scoring else ""


def write(program: Path, pairs: Path, requests: Path, ledger: Path) -> None:
    """Supply only training pairs and visible text to the writing process."""
    ledger.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=ledger.parent) as tmp:
        staged = Path(tmp) / ledger.name
        with requests.open("rb") as src, staged.open("wb") as dest:
            subprocess.run([program, pairs], stdin=src, stdout=dest, check=True)
        staged.replace(ledger)


def seal(job: Job, *, prompts: Path | None = None) -> None:
    """Record the exact inputs and outputs without reading any evaluation labels."""
    files = [prompts or job.requests]
    for name in job.conditions:
        files.extend((job.train(name), job.ledger(name)))
    with (job.out / "forecasts.sha256").open("w", encoding="utf-8") as record:
        for f in files:
            with f.open("rb") as file:
                digest = hashlib.file_digest(file, "sha256").hexdigest()
            print(digest, f, sep="  ", file=record)


def run(job: Job) -> None:
    """Write each condition from scratch in its own process."""
    exe = compile_program()
    for condition in job.conditions:
        write(exe, job.train(condition), job.requests, job.ledger(condition))
        print(job.direction, condition, flush=True)
    seal(job)


if __name__ == "__main__":
    task, _ = arguments(__doc__)
    run(task)
