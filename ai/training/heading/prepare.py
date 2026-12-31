"""Build the full-page observations and optional experiments with changing origins."""

from __future__ import annotations

import argparse
import shutil
import subprocess
from contextlib import ExitStack
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.boundaries.run import Boundary, Positions, Span, capitals, sample
from ai.training.completion.index import Index
from ai.training.corpus.encyclopedia import DEST
from ai.training.heading.openings import ARTICLES
from ai.training.heading.validation import WORK
from ai.training.heading.writer import LEAD

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

HERE = Path(__file__).parent
VARIANTS = ("start", "edge", "two", "upper")


class Placement(NamedTuple):
    """Search only inside this Collection for repeated Masses."""

    span: Span
    from_end: bool


def rules(name: Boundary, lead: Sequence[str]) -> dict[str, Placement]:
    """Use the same opening with an inferred, arbitrary or case-based second edge."""
    text = [w.casefold() for w in lead]
    first = name.begin(text)
    region = name.find(text)
    fixed = Span(first, min(first + 2, len(lead)))
    return {
        "start": Placement(region, from_end=False),
        "edge": Placement(region, from_end=True),
        "two": Placement(fixed, from_end=True),
        "upper": Placement(capitals(lead, first), from_end=True),
    }


def learn() -> Boundary:
    """Learn the markers here using the original every-sixteenth-row experiment."""
    positions = Positions.observe(sample(Index(DEST / "index")))
    positions.show()
    return Boundary.from_table(positions, 8)


def spans(markers: Boundary, variants: Iterable[str]) -> None:
    """Record training spans in page order without using any article title."""
    with ExitStack() as stack:
        files = {}
        for name in variants:
            folder = WORK / name
            folder.mkdir(exist_ok=True)
            shutil.copyfile(WORK / "mass.tsv", folder / "mass.tsv")
            files[name] = stack.enter_context((folder / "limits").open("wb"))
        with (WORK / "pairs.tsv").open(encoding="utf-8") as records:
            for row in records:
                lead = row.split("\t", 2)[1].split()
                if not 0 < len(lead) <= LEAD:
                    raise ValueError("Inconsistent lead")
                for name, p in rules(markers, lead).items():
                    if name in files:
                        files[name].write(bytes((*p.span, int(p.from_end))))


def build(directory: Path, target: Path) -> None:
    """Compile one pass and perform it under a separate set of outputs."""
    commands: dict[str, list[Path]] = {
        "encode": [directory] if directory == target else [directory, target],
        "count": [target],
    }
    if directory == target:
        commands = {"collect": [ARTICLES / "train", directory], **commands}
    for name, args in commands.items():
        exe = target / name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / f"{name}.cpp",
                "-o",
                exe,
            ],
            check=True,
        )
        subprocess.run([exe, *args], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--alternatives", nargs="+", choices=VARIANTS)
    opts = parser.parse_args()
    WORK.mkdir(exist_ok=True, parents=True)
    if opts.alternatives:
        spans(learn(), opts.alternatives)
        for alternative in opts.alternatives:
            build(WORK, WORK / alternative)
    else:
        build(WORK, WORK)
