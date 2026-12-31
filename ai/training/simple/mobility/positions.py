"""Predicting which ordinary uses will transfer to the other wording."""

from __future__ import annotations

import argparse
import subprocess
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.mobility.train import HOME, OUT, SOURCE, freeze, token_rows

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.mobility.train import Row

METHODS = (
    "all",
    "joint",
    "left",
    "right",
    "back",
    "near",
    "wide",
    "exact",
    "turned",
    "anyway",
    "away",
)
FILES = ("calibrate", "dev", "reserve", "test")
RECORD = Struct(f"<{3 + 5 * len(METHODS)}I")


class Entry(NamedTuple):
    """A proposed word or Collection aligned to a different one."""

    x: Row
    y: Row
    round: int
    support: int


class Support(NamedTuple):
    """Counts in training at the strongest available positions."""

    depth: int
    x: int
    y: int
    both: int
    neither: int

    @property
    def total(self) -> int:
        """Count distinct rows for this possible alignment."""
        return self.x + self.y + self.both + self.neither


class Claim(NamedTuple):
    """One question, placement and proposals for X and Y."""

    k: int
    row: int
    i: int
    counts: dict[str, Support]


def entries(path: Path) -> list[Entry]:
    """Parse the public table of exchangeable Masses."""
    result = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            x, y, r, n = line.strip().split("\t")
            result.append(Entry(tuple(x.split()), tuple(y.split()), int(r), int(n)))
    return result


def claims(path: Path) -> Iterator[Claim]:
    """Keep every witness, with unopposed answers and abstentions."""
    with path.open("rb") as f:
        while data := f.read(RECORD.size * 4096):
            for k, page, i, *others in RECORD.iter_unpack(data):
                yield Claim(
                    k,
                    page,
                    i,
                    {
                        m: Support(*others[5 * j : 5 * j + 5])
                        for j, m in enumerate(METHODS)
                    },
                )


def compile_reader(folder: Path) -> Path:
    """Build only a reader of ordinary queries, earlier predictions and training."""
    path = folder / "positions"
    with TemporaryDirectory(dir=folder) as tmp:
        target = Path(tmp) / "writer"
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                SOURCE / "positions.cpp",
                "-o",
                target,
            ],
            check=True,
        )
        target.replace(path)
    return path


def issue(
    program: Path,
    base: Path,
    lexicon: Path,
    paths: tuple[Path, Path],
    *,
    rivals: bool = False,
) -> None:
    """Write the entire ledger of ordinary questions without a second-account lookup."""
    source, dest = paths
    dest.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp)
        prompts = stage / "visible"
        with prompts.open("w", encoding="utf-8") as f:
            for row in token_rows(source):
                print(" ".join(row), file=f)
        out = stage / "answers"
        subprocess.run(
            [program, base, lexicon, prompts, out, *(["rivals"] if rivals else [])],
            check=True,
        )
        out.replace(dest)
        freeze_to(dest)


def freeze_to(dest: Path) -> None:
    """Keep one distinct output checksum per partition and cohort."""
    with TemporaryDirectory(dir=dest.parent) as tmp:
        folder = Path(tmp)
        freeze(folder, [dest])
        (folder / "written.sha256").replace(dest.with_suffix(".sha256"))


def addresses(split: str, *, different: bool = False) -> tuple[Path, Path]:
    """Organize ordinary questions independently in the two cohorts."""
    alternate = "different" if different else ""
    return (
        HOME / alternate / f"{split}.en.txt",
        OUT / "claims" / alternate / f"{split}.claims",
    )


def main() -> None:
    """Choose one split and one cohort at a time."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=FILES)
    parser.add_argument("--different", action="store_true")
    parser.add_argument("--rivals", action="store_true")
    args = parser.parse_args()
    program = compile_reader(OUT)
    source, dest = addresses(args.split, different=args.different)
    if args.rivals:
        dest = dest.with_suffix(".rivals.bin")
    issue(program, OUT, OUT / "exchanges.tsv", (source, dest), rivals=args.rivals)


if __name__ == "__main__":
    main()
