"""Record the remaining first decisions using only saved training counts and replies."""

from __future__ import annotations

import argparse
from contextlib import ExitStack
from dataclasses import astuple, dataclass, fields
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

from ai.training.prose.joint.shapes.check.replay import BASE
from ai.training.prose.joint.shapes.check.sample import WORK, recorded
from ai.training.prose.joint.shapes.remaining.rules import ABSENT, elect, survivors

if TYPE_CHECKING:
    from collections.abc import Iterator
    from typing import BinaryIO

    from ai.training.prose.joint.shapes.check.sample import Tie

LITERAL = Struct("<8I")
CHANGE = Struct("<7I")
OUTPUT = WORK / "remaining"


def changes(stream: BinaryIO) -> Iterator[tuple[int, int]]:
    """Use just the first of six proposals in each changed reply."""
    prev = -1
    while block := stream.read(CHANGE.size * 4096):
        for request, y, *_ in CHANGE.iter_unpack(block):
            if request <= prev:
                raise ValueError("Out of order changes")
            prev = request
            yield int(request), int(y)


class Exchange:
    """Recover sparse altered first choices in request order."""

    def __init__(self, stream: BinaryIO) -> None:
        """Start before opening any author outcome."""
        self.records = changes(stream)
        self.current = next(self.records, None)

    def answer(self, request: int, first: int) -> int:
        """Preserve the original One choice if a change is absent."""
        while self.current and self.current[0] < request:
            self.current = next(self.records, None)
        if self.current and self.current[0] == request:
            return self.current[1]
        return first


@dataclass
class Coverage:
    """Track the original alternatives and progressively narrower decisions."""

    ties: int = 0
    offered: int = 0
    excluded: int = 0
    retained: int = 0
    resolved: int = 0
    remaining: int = 0
    active_answers: int = 0

    def add(self, n: int, kept: int) -> None:
        """Count the prompt once whether it changes or stays put."""
        self.ties += 1
        self.offered += n
        self.retained += kept
        self.excluded += kept == 0
        self.resolved += kept == 1
        if kept >= 2:
            self.remaining += 1
            self.active_answers += kept


def ending(one: BinaryIO, t: Tie) -> tuple[int, int]:
    """Check the original vote and site before interpreting the count columns."""
    one.seek(LITERAL.size * t.request)
    width, n, _, _, _, site, votes, flags = LITERAL.unpack(one.read(LITERAL.size))
    if not (
        1 <= width <= 4
        and flags & 4
        and votes * len(t.masses) <= n <= 256
        and t.witnesses[0] == site
    ):
        raise ValueError(f"Incorrect first tie at {t.request}")
    return width, votes


def write(data: str, dest: Path) -> None:
    """Verify every eligible Short answer before saving the unresolved replies."""
    pilot = data == "pilot"
    base = BASE / "pilot" if pilot else BASE.parent
    index = base / "links" / "index"
    literal = base / "prose" / "literal"
    offsets = memoryview((index / "counts").read_bytes()).cast("I")
    ends = (index / "starts").stat().st_size // 4 - 1
    counts = {w: Coverage() for w in range(1, 5)}
    with ExitStack() as stack:
        one = stack.enter_context((literal / "dev.one").open("rb"))
        short = Exchange(stack.enter_context((literal / "dev.short_next").open("rb")))
        strong = (
            None
            if pilot
            else Exchange(stack.enter_context((literal / "dev.strong_next").open("rb")))
        )
        out = stack.enter_context((dest / "decisions").open("w", encoding="ascii"))
        for t in recorded(WORK / data, offsets, ends):
            w, votes = ending(one, t)
            if w == 4:
                counts[w].add(len(t.masses), 0)
                continue
            kept = survivors(w, t.cells, votes)
            counts[w].add(len(t.masses), len(kept))
            first = t.masses[0]
            if short.answer(t.request, first) != t.masses[kept[0]]:
                raise ValueError(f"Short disagrees at {t.request}")
            if len(kept) > 1:
                other = ABSENT if strong is None else strong.answer(t.request, first)
                print(elect(t, w, kept, other).encode(), file=out)
    with (dest / "coverage.tsv").open("w", encoding="ascii") as f:
        print("width", *(x.name for x in fields(Coverage)), sep="\t", file=f)
        for w, item in counts.items():
            print(w, *astuple(item), sep="\t", file=f)


def main() -> None:
    """Keep partial runs separate."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", choices=("pilot", "dev"))
    data = parser.parse_args().data
    folder = OUTPUT / data
    folder.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=folder) as tmp:
        stage = Path(tmp)
        write(data, stage)
        for item in stage.iterdir():
            item.replace(folder / item.name)
    print((folder / "coverage.tsv").read_text(encoding="ascii"), end="")


if __name__ == "__main__":
    main()
