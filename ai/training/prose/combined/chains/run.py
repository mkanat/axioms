"""Score all chains from sealed answers, including a short check against shared totals."""

from __future__ import annotations

import argparse
import csv
import subprocess
import unicodedata
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.prepare import DATA
from ai.training.prose.run import compile_program, home

if TYPE_CHECKING:
    from collections.abc import Iterator

SCRATCH = DATA / "combined" / "chains"
HORIZONS = (1, 2, 3, 6, 12, 18, 24, 36, 60, 120)


@dataclass(frozen=True, slots=True, kw_only=True)
class Case:
    """Partition and optional second frozen pair of sparse reply ledgers."""

    split: str
    pilot: bool = False
    extra: Path | None = None

    def __post_init__(self) -> None:
        """Disallow a nonexistent pilot partition."""
        if self.split not in {"dev", "test"} or (self.pilot and self.split != "dev"):
            raise ValueError("Supply dev or test, using only dev in the pilot")

    @property
    def root(self) -> Path:
        """Open either the rehearsal or the full training and writing trees."""
        return home(pilot=self.pilot)

    @property
    def out(self) -> Path:
        """Keep all derived files in one directory for each run."""
        where = SCRATCH / "agreement" if self.extra else SCRATCH
        return where / ("pilot" if self.pilot else self.split)

    @property
    def text(self) -> Path:
        """Source of opening positions and real Mass IDs used for evaluation."""
        return self.root / "prose" / self.split

    @property
    def training(self) -> Path:
        """Directory containing the position index."""
        return self.root / "links" / "index"

    def table(self, name: str, suffix: str) -> Path:
        """Choose the proper location for the independent article writer."""
        base = self.root / "prose" / name
        if self.pilot and name == "history":
            base = DATA / "history" / "pilot"
        return base / f"{self.split}.{suffix}"


def parse(description: str | None) -> Case:
    """Use the same options for compilation, independent replay and live checks."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument("--pilot", action="store_true")
    other = parser.add_mutually_exclusive_group()
    other.add_argument(
        "--corroborate", action="store_true", help="include the later agreement writer"
    )
    other.add_argument(
        "--additional", type=Path, help="alternative path stem for the agreement writer"
    )
    args = parser.parse_args()
    stem = (
        home(pilot=args.pilot) / "prose" / "combined" / "agreement" / args.split
        if args.corroborate
        else args.additional
    )
    return Case(split=args.split, pilot=args.pilot, extra=stem)


def records(path: Path) -> Iterator[dict[str, str]]:
    """Read the compact text summaries or one verification sample."""
    with path.open(encoding="utf-8", newline="") as source:
        yield from csv.DictReader(source, delimiter="\t")


def kind(word: str) -> int:
    """Classify by all letters, all punctuation, all decimal digits or other."""
    if word.isalpha():
        return 0
    if word and all(unicodedata.category(c).startswith("P") for c in word):
        return 1
    return 2 if word.isdecimal() else 3


def classes(data: Case, target: Path) -> None:
    """Classify every spelling once and compare with the shared letter flags."""
    marks = bytearray()
    for path in (data.training / "words", data.text / "new"):
        with path.open(encoding="utf-8") as stream:
            marks.extend(kind(word.rstrip("\n")) for word in stream)
    if bytes(t == 0 for t in marks) != (data.text / "letters").read_bytes():
        raise ValueError("Alphabetic spellings disagree")
    target.write_bytes(marks)


def check(data: Case, stage: Path) -> None:
    """Reproduce the common One and combined numbers with six commitments."""
    runs = {(r["writer"], int(r["h"])): r for r in records(stage / "runs.tsv")}
    for voice, task in (("whole", "six"), ("column", "next")):
        tables = [(data.table("combined", f"{task}.broad.tsv"), "one", "combined")]
        if data.extra:
            tables.append(
                (
                    data.extra.with_name(data.extra.name + f".{task}.tsv"),
                    "combined",
                    "corroborate",
                )
            )
        for path, base, trial in tables:
            if not path.exists():
                print("No independent shared result yet", path)
                continue
            shared = next(
                r
                for r in records(path)
                if r.get("group") == "all"
                or (
                    r.get("slice") == "all"
                    and r["trial"] == "agreement"
                    and r["comparison"] == "primary"
                )
            )
            for writer, label in ((base, "base"), (trial, "trial")):
                totals = {h: runs[(f"{writer}_{voice}_6", h)] for h in HORIZONS}
                same = {
                    "n": totals[1]["cuts"],
                    label + "1": totals[1]["through"],
                    label + "_full": totals[6]["through"],
                }
                for h in (2, 3, 6):
                    same[f"n{h}"] = totals[h]["available"]
                    same[f"{label}{h}"] = totals[h]["hits"]
                if not same.items() <= shared.items():
                    raise ValueError(
                        f"Independent results disagree for {writer} on {task}"
                    )
            print("Both sets of counts agree with", path)


def shared(data: Case, stage: Path) -> None:
    """Expose only the original study's two shared interfaces, preserving prior files."""
    if not data.extra:
        return
    primary = Case(split=data.split, pilot=data.pilot).out
    primary.mkdir(parents=True, exist_ok=True)
    for name in ("runs.tsv", "events.tsv"):
        projection = stage / ("first_" + name)
        with (
            (stage / name).open(encoding="utf-8", newline="") as source,
            projection.open("w", encoding="utf-8", newline="") as dest,
        ):
            lines = csv.reader(source, delimiter="\t")
            output = csv.writer(dest, delimiter="\t", lineterminator="\n")
            labels = [key for key in next(lines) if not key.startswith("corroborate_")]
            output.writerow(labels)
            for row in lines:
                if name == "events.tsv":
                    old = row[: len(labels)]
                    longest = max(int(value.partition(".")[0]) for value in old[7:])
                    if longest >= 6 and longest > max(map(int, old[4:7])):
                        output.writerow(old)
                elif not row[0].startswith("corroborate_"):
                    output.writerow(row)
        final = primary / name
        if not final.exists():
            final.hardlink_to(projection)
        if final.read_bytes() != projection.read_bytes():
            raise ValueError(f"Prior shared results differ at {final}")
        projection.unlink()


def run(data: Case) -> None:
    """Publish after the forward, backward and shared checks succeed."""
    data.out.mkdir(parents=True, exist_ok=True)
    program = compile_program("combined/chains/score")
    with TemporaryDirectory(dir=data.out) as temp:
        stage = Path(temp)
        cards = stage / "classes"
        classes(data, cards)
        subprocess.run(
            [
                program,
                data.root,
                data.split,
                "pilot" if data.pilot else "full",
                stage,
                data.extra or "-",
                cards,
            ],
            check=True,
        )
        check(data, stage)
        shared(data, stage)
        for path in stage.glob("*.tsv"):
            path.replace(data.out / path.name)


if __name__ == "__main__":
    run(parse(__doc__))
