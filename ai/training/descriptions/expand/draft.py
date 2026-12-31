"""Write up to 36 positions, either keeping one origin or finding a new one every six."""

from __future__ import annotations

import argparse
import hashlib
import subprocess
from itertools import starmap
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.expand import inputs, ledger, run

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.descriptions.expand.inputs import Ids


STEPS = 6
LONG = 36
METHODS = (
    "plain",
    "column",
    "aligned",
    "forward",
    "reciprocal",
    "near",
    "together",
    "backed",
)
HEADER = Struct("<42I")
STEP = Struct("<13I")


class Trace(NamedTuple):
    """Visible evidence at the start of one decision."""

    donor: int
    left: int
    inserted: int
    removed: int
    cut: int
    mode: int
    suffix: int
    sites: int
    votes: int
    tied: int
    position: int
    earlier: int
    varied: int


class Draft(NamedTuple):
    """Each available word up to the final decision and its source information."""

    number: int
    method: str
    reopen: bool
    halt: int
    words: Ids
    steps: tuple[Trace, ...]

    @property
    def name(self) -> str:
        """Name the writer and frequency of looking again."""
        return self.method + ("_again" if self.reopen else "_once")


def read(path: Path) -> Iterator[Draft]:
    """Retain the address of every contributing paragraph."""
    with path.open("rb") as stream:
        while line := stream.read(HEADER.size):
            i, method, reopen, n, size, halt, *words = HEADER.unpack(line)
            values = stream.read(STEPS * STEP.size)
            if (
                len(values) != STEPS * STEP.size
                or n > STEPS
                or size > LONG
                or not all(words[:size])
                or any(words[size:])
            ):
                raise ValueError("Invalid draft")
            steps = tuple(starmap(Trace, STEP.iter_unpack(values)))[:n]
            if method >= len(ledger.METHODS) or reopen > 1 or halt > 2 or not n:
                raise ValueError("Inconsistent conditions")
            yield Draft(
                i,
                ledger.METHODS[int(method)],
                bool(reopen),
                halt,
                tuple(words[:size]),
                steps,
            )


def ordering(n: int) -> bytes:
    """Choose a stable sample of prompts without peeking at outcomes."""
    return hashlib.sha256(f"expand/36/{n}".encode()).digest()


def chosen(row: ledger.Decisions) -> bool:
    """Keep a changed placement in the proposed six."""
    d = row.proposals["reciprocal"]
    return (
        d.position != ledger.MISSING and d.response != row.proposals["aligned"].response
    )


def sample(folder: Path, *, pilot: bool) -> None:
    """Include an unselected sample and up to 2,500 additional cases of movement."""
    broad = set()
    motion = []
    for row in ledger.read(folder / "primary.ledger"):
        rank = ordering(row.n)
        if rank[0] < 8 or pilot:
            broad.add(row.n)
        if chosen(row):
            motion.append((rank, row.n))
    moved = {i for _, i in sorted(motion)[:2500]}
    with (
        (folder / "input").open(encoding="ascii") as lines,
        (folder / "selected").open("w", encoding="ascii") as out,
        (folder / "groups").open("w", encoding="ascii") as flags,
    ):
        for n, line in enumerate(lines):
            if n in broad or n in moved:
                out.write(line)
                print(n, int(n in broad), int(n in moved), file=flags)
    print(folder, len(broad), "broad,", len(moved), "moved of", len(motion), flush=True)


def write(binary: Path, index: Path, folder: Path) -> None:
    """Write one binary with all controls, reading no target data."""
    with TemporaryDirectory(dir=folder) as temp:
        out = Path(temp) / "drafts"
        subprocess.run([binary, index, folder / "selected", out], check=True)
        out.replace(folder / "drafts")


def main() -> None:
    """Take decisions from the sealed, single-step primary comparison."""
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("part", choices=("dev", "test"))
    p.add_argument("--cut", type=int, choices=(2, 8), default=8)
    p.add_argument("--pilot", action="store_true")
    args = p.parse_args()
    if args.pilot and args.part != "dev":
        p.error("Pilot uses dev only")
    base = inputs.work(pilot=args.pilot)
    folder = base / args.part / str(args.cut)
    sample(folder, pilot=args.pilot)
    write(run.build("generate", base), inputs.index(pilot=args.pilot), folder)


if __name__ == "__main__":
    main()
