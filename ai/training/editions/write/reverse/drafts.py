"""Send the previous writer's drafts and source intervals back through their origins."""

from __future__ import annotations

import subprocess
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.ledger import COLUMNS, FIELDS, MAIN
from ai.training.editions.write.run import END, OUT, arguments

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.editions.write.run import Direction, Seq


HERE = Path(__file__).parent
DATA = OUT / "reverse"


def compile_program(out: Path = DATA) -> Path:
    """Compile just the check against a separately aligned training corpus."""
    out.mkdir(parents=True, exist_ok=True)
    exe = out / "recover"
    with TemporaryDirectory(dir=out) as tmp:
        filename = Path(tmp) / exe.name
        subprocess.run(
            [
                "g++",
                "-std=c++20",
                "-Wall",
                "-Wextra",
                "-Werror",
                "-O3",
                HERE / "recover.cpp",
                "-o",
                filename,
            ],
            check=True,
        )
        filename.replace(exe)
    return exe


class Stamp(NamedTuple):
    """One forward decision and the counts on which it was based."""

    i: int
    j: int
    x: Seq
    y: Seq
    n: int
    sites: int
    depth: int

    @classmethod
    def parse(cls, x: Seq, y: Seq, step: str) -> Stamp:
        """Extract the occupied intervals from the recorded positions."""
        u, v, s, t, h, _, n, total, d = map(int, step.split(","))
        if s or min(t, h) < 1 or u + t > len(x) or v + h > len(y):
            raise ValueError("Invalid position")
        return cls(u, v, x[u : u + t], y[v : v + h], n, total, d)

    @property
    def coordinates(self) -> tuple[int, int, int, int]:
        """Both starting positions and the two widths."""
        return self.i, self.j, len(self.x), len(self.y)


class Back(NamedTuple):
    """Recoveries under each method of counting reverse evidence."""

    full: int
    draft: int
    left: int
    alone: int
    n: int
    sites: int
    depth: int
    witness: int


@dataclass(frozen=True)
class Draft:
    """Only the supplied passage, the proposed rendering and the exchanged parts."""

    source: Seq
    written: Seq
    changes: tuple[Stamp, ...]

    @classmethod
    def read(cls, request: str, output: str) -> Draft:
        """Recheck every cut and its boundaries when recovering the draft."""
        a, p = request.removesuffix("\n").split("\t")
        raw = output.removesuffix("\n").split("\t")
        if p or len(raw) != len(COLUMNS) or raw[0] != "0":
            raise ValueError("Expected an unprompted draft")
        x = (*a.split(), END)
        y = tuple(raw[len(FIELDS) + MAIN].split())
        if y[-1] != END or END in y[:-1]:
            raise ValueError("Missing end boundary")
        changes = []
        i = j = 0
        steps = raw[-1].split()
        for step in steps:
            change = Stamp.parse(x, y, step)
            if (change.i, change.j) != (i, j):
                raise ValueError("Discontinuous exchange")
            if change.x != change.y:
                if not 2 <= change.n <= change.sites or change.depth < 1:
                    raise ValueError("No votes for an exchange")
                changes.append(change)
            i += len(change.x)
            j += len(change.y)
        if (i, j, len(steps), len(changes)) != (
            len(x),
            len(y),
            int(raw[-3]),
            int(raw[-2]),
        ):
            raise ValueError("Draft length or counts disagree")
        return cls(x, y, tuple(changes))

    def message(self) -> str:
        """Give the checker positions without any votes or genuine reference text."""
        spans = " ".join(str(x) for step in self.changes for x in step.coordinates)
        return "\t".join(
            (" ".join(self.source[:-1]), " ".join(self.written[:-1]), spans)
        )


def drafts(direction: Direction, split: str) -> Iterator[Draft]:
    """Read the original unprompted outputs without loading references."""
    if direction.step != 1 or direction.words_only:
        raise ValueError("Expected every passage including punctuation")
    folder = direction.folder
    with (
        (folder / f"{split}.start.requests").open(encoding="utf-8") as requests,
        (folder / f"{split}.start.tsv").open(encoding="utf-8") as ledger,
    ):
        if tuple(next(ledger).split()) != COLUMNS:
            raise ValueError("Draft fields changed")
        for a, b in zip(requests, ledger, strict=True):
            yield Draft.read(a, b)


def output(direction: Direction, split: str) -> Path:
    """Name a raw check ledger."""
    return DATA / f"{split}.{direction.name}.tsv"


def inspect(direction: Direction, split: str, exe: Path) -> None:
    """Reverse the writer's training file and check only the draft proposals."""
    with TemporaryDirectory(dir=DATA) as tmp:
        source = Path(tmp) / "input"
        target = Path(tmp) / "output"
        with source.open("w", encoding="utf-8") as f:
            for item in drafts(direction, split):
                print(item.message(), file=f)
        with source.open("rb") as f, target.open("wb") as out:
            subprocess.run(
                [exe, direction.folder / "train"], stdin=f, stdout=out, check=True
            )
        target.replace(output(direction, split))


def checked(
    direction: Direction, split: str
) -> Iterator[tuple[Draft, tuple[Back, ...]]]:
    """Join reversal evidence to the generating decisions."""
    with output(direction, split).open(encoding="utf-8") as f:
        for item, line in zip(drafts(direction, split), f, strict=True):
            reversals = []
            for change, code in zip(item.changes, line.split(), strict=True):
                values = tuple(map(int, code.split(",")))
                if values[:4] != change.coordinates:
                    raise ValueError("Changed positions disagree")
                reversals.append(Back(*values[4:]))
            yield item, tuple(reversals)


if __name__ == "__main__":
    sample, jobs = arguments(__doc__)
    program = compile_program()
    for job in jobs:
        print(sample, job.name, flush=True)
        inspect(job, sample, program)
