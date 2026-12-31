"""Pass sealed openings, chosen anchors and observed suffix widths to the writer."""

from __future__ import annotations

import argparse
import subprocess
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.after.prepare import OUT as AFTER
from ai.training.recurrence.after.prepare import read
from ai.training.recurrence.ledger import DATA, SOURCE, numbers, records
from ai.training.recurrence.structure.collect import WORK as STRUCTURE
from ai.training.recurrence.survey import DIRECTORY, compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq

WORK = DIRECTORY / "interior"
KINDS = ("prefix", "observed", "generated")


class Request(NamedTuple):
    """Represent a single aligned prefix before any answer lookup."""

    number: int
    row: int
    cut: int
    frame: int
    width: int
    b: int
    c: int
    literal: int
    pool: int
    matched: int
    sites: int
    first: int
    visible: Seq

    def line(self) -> str:
        """Write only the visible words and decisions already made for this opening."""
        return " ".join(map(str, (*self[:-1], *self.visible)))

    @classmethod
    def parse(cls, x: str) -> Request:
        """Read the compact representation back."""
        a = numbers(x)
        return cls(
            a[0],
            a[1],
            a[2],
            a[3],
            a[4],
            a[5],
            a[6],
            a[7],
            a[8],
            a[9],
            a[10],
            a[11],
            a[12:],
        )


def useful(d: Record, width: int) -> bool:
    """Skip only cases where interior comparison cannot change the response."""
    size = int(d["cut"]) - int(d["w"])
    return (
        int(d["sites"]) > 1 and int(d["matched"]) < size and int(d["b"]) + width < size
    )


def prefixes(split: str) -> Iterator[Request]:
    """Look up only the visible prefix's suffix width, using its stored address."""
    prose = EARLIER / "prose"
    one = binary(prose / "literal" / f"{split}.one")
    starts = binary(prose / split / "starts")
    with (DATA / f"{split}.requests").open(encoding="utf-8") as f:
        earlier = records(STRUCTURE / f"{split}.exact.tsv")
        for i, (x, d) in enumerate(zip(f, earlier, strict=True)):
            row, q = int(d["row"]), int(d["cut"])
            width = one[8 * (starts[row] + q - row - 3)]
            if not useful(d, width):
                continue
            p = numbers(x)
            if p[:2] != (row, q) or not 0 < width <= q:
                raise ValueError("Incorrect opening")
            yield Request(
                i,
                row,
                q,
                int(d["frame"]),
                int(d["w"]),
                int(d["b"]),
                int(d["c"]),
                width,
                int(d["pool_sites"]),
                int(d["matched"]),
                int(d["sites"]),
                numbers(d["move_vote"])[2],
                p[2 : 2 + q],
            )


def renewed(split: str, kind: str) -> Iterator[Request]:
    """For an available renewed origin, use only its return witnesses."""
    earlier = records(AFTER / f"{split}.{kind}.next")
    for i, (p, d) in enumerate(zip(read(split, kind), earlier, strict=True)):
        if (int(d["row"]), int(d["cut"])) != (p.row, p.cut):
            raise ValueError("Inconsistent post-return request")
        n = int(d["renew_n"])
        if n:
            yield Request(
                i,
                p.row,
                p.start,
                p.frame,
                p.width,
                int(d["b"]),
                int(d["c"]),
                0,
                n,
                0,
                0,
                numbers(d["renew_vote"])[2],
                p.visible[: p.start],
            )


def prepare(split: str, kind: str) -> None:
    """Write the separate streams. Keep request indices in the original order."""
    WORK.mkdir(parents=True, exist_ok=True)
    seen = 0
    with (WORK / f"{split}.{kind}").open("w", encoding="utf-8") as f:
        for r in prefixes(split) if kind == "prefix" else renewed(split, kind):
            print(r.line(), file=f)
            seen += 1
    print(split, kind, seen, flush=True)


def run(split: str) -> None:
    """Produce three ledgers without reading outcomes."""
    paths = []
    for kind in KINDS:
        prepare(split, kind)
        paths.append(WORK / f"{split}.{kind}")
    subprocess.run(
        [compile_program("interior/inside"), SOURCE / "index", DATA, *paths], check=True
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
