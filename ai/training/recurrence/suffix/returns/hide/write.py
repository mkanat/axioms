"""Hold b, c and the receiver width fixed, then omit only B identity."""

from __future__ import annotations

import argparse
import subprocess
from array import array
from collections import defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.recurrence.ledger import DATA, SOURCE, numbers, records
from ai.training.recurrence.suffix.audit import origins
from ai.training.recurrence.suffix.returns.write import OUTPUT
from ai.training.recurrence.survey import compile_program

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq

DEST = OUTPUT / "hide"


class Frame(NamedTuple):
    """Two shared Collections and the previously selected opening width."""

    c: Seq
    b: Seq
    w: int


def selected(split: str) -> Iterator[Frame]:
    """Each request ends at the last visible Mass. Take only widths from the writer."""
    with (DATA / f"{split}.requests").open(encoding="ascii") as source:
        for line, row in zip(source, records(DATA / f"{split}.tsv"), strict=True):
            p = numbers(line)
            if p[:2] != (int(row["row"]), int(row["cut"])):
                raise ValueError("Misaligned requests")
            visible = p[2 : 2 + p[1]]
            w, b, c = (int(row[k]) for k in ("w", "b", "c"))
            if w + b + c > len(visible):
                raise ValueError("Overlapping anchors")
            yield Frame(visible[-c:], visible[w : w + b], w)


def ordered(split: str) -> dict[Seq, list[Frame]]:
    """Group the unique requests by final anchor and length of first anchor."""
    groups: dict[Seq, list[Frame]] = defaultdict(list)
    for q in sorted(set(selected(split)), key=lambda q: (q.c, len(q.b), q.b, q.w)):
        groups[q.c].append(q)
    return groups


def prepare(split: str) -> None:
    """Keep all aligned appearances in original training order."""
    DEST.mkdir(parents=True, exist_ok=True)
    t = Index(SOURCE / "index")
    grouped = ordered(split)
    with (
        (DEST / f"{split}.inputs").open("w", encoding="ascii") as file,
        (DEST / f"{split}.positions").open("wb") as data,
    ):
        for c, frames in grouped.items():
            hits = origins(t, c)
            print(len(c), len(hits), len(frames), file=file)
            array("I", hits).tofile(data)
            for f in frames:
                print(len(f.b), f.w, *f.b, file=file)


def run(split: str) -> None:
    """Search the same sites with and without the earlier Mass test."""
    prepare(split)
    exe = compile_program("suffix/returns/hide/vote")
    subprocess.run([exe, SOURCE / "index", DATA, DEST / split], check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
