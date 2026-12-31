"""Retain compact, text-free counts and original proposal digests across cohorts."""

from __future__ import annotations

import argparse
import hashlib
from contextlib import ExitStack
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.simple.shapes import certain, compose, echo, family
from ai.training.simple.shapes.outcomes import Outcome
from ai.training.simple.shapes.rows import HERE, TASKS, WORK
from ai.training.simple.shapes.sheet import check
from ai.training.simple.shapes.write import ROLES

if TYPE_CHECKING:
    from collections.abc import Iterator, Sequence
    from typing import TextIO

PILOTS = ("calibrate", "dev")
EVAL = ("reserve", "test", "different/reserve", "different/test", "prompts")
BANKS = ("", certain.NAME, family.NAME, echo.NAME, compose.NAME)
TRAIN = (
    "train.json",
    "counts.tsv",
    "observed.tsv",
    "extended.tsv",
    "moved.tsv",
    "used",
    "origins.bin",
    "origins_extra.bin",
)
CORE = {
    "joint",
    "across",
    "later",
    "prior",
    "fixed",
    "extend",
    "guarded",
    "reverse",
    "conserve",
}
SUBSETS = {
    "complete",
    "partial",
    "diffuse",
    "new_units",
    "frame_new",
    "unseen_both",
    "separated",
    "distinct_changes",
    "attested",
    "close_aligned",
    "ordinary",
}


def rows(path: Path) -> Iterator[list[str]]:
    """Read one numeric table without its header."""
    with path.open(encoding="utf-8") as f:
        next(f)
        for line in f:
            yield line.rstrip("\n").split("\t")


def header(stack: ExitStack, path: Path, *names: str) -> TextIO:
    """Record the partition and direction at the start of every row."""
    out = stack.enter_context(path.open("w", encoding="utf-8"))
    print("part", "order", *names, sep="\t", file=out)
    return out


def include(study: str, name: str, subset: str, method: str) -> bool:
    """Retain primary and control rows while leaving full tables in the work area."""
    if study == "local":
        return subset in {"all", "available", "minority"} or (
            name == "given_opening" and subset.startswith("actual_")
        )
    if study == family.NAME:
        if name in {"continuation", "parallel"}:
            return subset in {"all", "competing"} or (
                subset
                in {
                    "observed_she",
                    "observed_he",
                    "competing_new_mass",
                    "competing_new_payloads",
                    "competing_agree",
                    "competing_conflict",
                }
                and method
                in {
                    "signed",
                    "global_signed",
                    "free",
                    "first",
                    "shifted",
                    "before",
                    "masked",
                    "reversed",
                }
            )
        return subset == "all" and method in {
            "copy_last",
            "across",
            "joint",
            "fixed",
            "signed",
            "mode",
        }
    if study == echo.NAME:
        return echo_row(name, subset, method)
    return subset in {
        "all",
        "different_length",
        "different_words",
        "new_mass",
        "repeat",
    }


def echo_row(name: str, subset: str, method: str) -> bool:
    """Retain literal and copied alternatives for the new-opening task."""
    if name in {"continuation", "parallel"}:
        return subset in {
            "all",
            "anchored",
            "repeat_anchored",
            "repeat",
            "repeat_letter",
            "letter",
            "unobserved_mass",
        }
    if name.endswith("_recovered"):
        return subset in {"shared", "additional"} or (
            method == "shared" and subset in {"new_word", "new_mass", "new_output"}
        )
    return subset in {"all", "member", "shared", "additional"} and method in {
        "separate",
        "shared",
        "coupled",
        "reversed",
        "bare",
        "bounded",
        "literal",
        "position",
        "signed",
        "across",
    }


class Tables:
    """Write each table with the exact numerator and its corresponding population."""

    def __init__(self, out: Path, stack: ExitStack) -> None:
        """Separate population, local, paired and specific transfer questions."""
        self.population = header(
            stack, out / "population.tsv", "study", "condition", "count"
        )
        self.local = header(
            stack, out / "local.tsv", "task", "group", "method", *Outcome._fields
        )
        self.paired = header(
            stack,
            out / "paired.tsv",
            "task",
            "group",
            "base",
            "alternative",
            "metric",
            "total",
            "won",
            "lost",
            "both_acted",
            "won_given_both",
            "lost_given_both",
        )
        self.special = header(
            stack,
            out / "specific.tsv",
            "study",
            "measure",
            "group",
            "n",
            "method",
            "count",
            "base",
            "base_only",
            "method_only",
        )
        self.hashes = stack.enter_context(
            (out / "outputs.sha256").open("w", encoding="utf-8")
        )
        for name in TRAIN:
            file = WORK / name
            with file.open("rb") as stream:
                code = hashlib.file_digest(stream, "sha256").hexdigest()
            print(f"{code}  {file}", file=self.hashes)

    def compare(self, folder: Path, part: str, order: str) -> None:
        """Retain all methods on the unselected and locally aligned requests."""
        for row in rows(folder / "scores.tsv"):
            _, group, method = row[:3]
            if folder.parent.name == certain.NAME and method in ROLES:
                continue
            if group in {"all", "aligned"} or (method in CORE and group in SUBSETS):
                print(part, order, *row, sep="\t", file=self.local)
        for row in rows(folder / "contrasts.tsv"):
            _, group, _, alternative, measure = row[:5]
            primary = (group, measure) in {("aligned", "exact"), ("all", "whole")}
            if primary or (
                group in {"diffuse", "complete"}
                and measure == "exact"
                and alternative in CORE
            ):
                print(part, order, *row, sep="\t", file=self.paired)

    def gather(self, part: str, order: str, bank: str) -> None:
        """Combine the archive without ever reading original article text."""
        folder = WORK / part / bank / order
        if not folder.is_dir():
            raise ValueError(f"Missing evaluation {folder}")
        if bank in {"", certain.NAME}:
            self.compare(folder, part, order)
        if bank == certain.NAME:
            return
        study = bank or "local"
        with (folder / "population.tsv").open(encoding="utf-8") as f:
            for line in f:
                print(
                    part,
                    order,
                    study,
                    line.rstrip("\n"),
                    sep="\t",
                    file=self.population,
                )
        for path in sorted(folder.glob("*.tsv")):
            if path.stem in {"population", "scores", "contrasts"}:
                continue
            for row in rows(path):
                if include(study, path.stem, row[0], row[2]):
                    print(
                        part, order, study, path.stem, *row, sep="\t", file=self.special
                    )

    def part(self, part: str) -> None:
        """Check answer manifests once more and retain all digests."""
        tasks = TASKS[:2] if part == "prompts" else TASKS
        for bank in BANKS:
            folder = WORK / part / bank
            manifest = folder / "outputs.sha256"
            check(manifest, [folder / f"{task}.answers.tsv" for task in tasks])
            self.hashes.write(manifest.read_text(encoding="utf-8"))
            for order in ("main",) if part == "prompts" else ("main", "mirror"):
                self.gather(part, order, bank)


def export(out: Path, parts: Sequence[str]) -> None:
    """Archive selected rows after every answer table has been verified."""
    out.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        tables = Tables(out, stack)
        for p in parts:
            tables.part(p)


def verify(out: Path, parts: Sequence[str]) -> None:
    """Check every byte against a fresh export."""
    with TemporaryDirectory(dir=WORK) as temp:
        folder = Path(temp)
        export(folder, parts)
        for path in sorted(folder.iterdir()):
            if path.read_bytes() != (out / path.name).read_bytes():
                raise ValueError(f"Archive changed in {path.name}")
            print("verified", path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("pilot", "publish", "verify"))
    args = parser.parse_args()
    if args.mode == "pilot":
        export(WORK / "results", PILOTS)
    elif args.mode == "publish":
        export(HERE / "results", (*PILOTS, *EVAL))
    else:
        verify(HERE / "results", (*PILOTS, *EVAL))
