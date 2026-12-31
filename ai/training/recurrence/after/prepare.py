"""Make two sets of visible prefixes, ending precisely at a returned Collection."""

from __future__ import annotations

import argparse
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.ledger import DATA, SOURCE, Vote, load, numbers, records
from ai.training.recurrence.openings import Frame, read_frames
from ai.training.recurrence.policy import use

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Record, Seq


OUT = DATA.parent / "after"
ABSENT = 2**32 - 1


class Opening(NamedTuple):
    """An independently available prefix and its earlier alignment."""

    row: int
    cut: int
    width: int
    step: int
    current: int
    b: int
    c: int
    frame: int
    winner: int
    count: int
    visible: Seq

    @property
    def start(self) -> int:
        """Locate the new occurrence of X."""
        return self.cut + self.step

    def line(self) -> str:
        """List the fields before the visible words in file order."""
        return " ".join(map(str, (*self[:-1], *self.visible)))

    @classmethod
    def parse(cls, line: str) -> Opening:
        """Require both occurrences in every prompt."""
        x = numbers(line)
        result = cls(x[0], x[1], x[2], x[3], x[4], x[5], x[6], x[7], x[8], x[9], x[10:])
        if (
            len(result.visible) != result.start + result.width
            or result.visible[: result.width] != result.visible[result.start :]
        ):
            raise ValueError("Incorrect occurrence boundary")
        return result


def opening(table: dict[Frame, int], d: Record, p: Seq, v: Vote | None) -> Opening:
    """Close the interval with X, using no votes for a natural observed return."""
    w = int(d["w"])
    if v is None:
        h, first, count = 0, ABSENT, 0
        d_words = ()
    else:
        h, first, count = v.step, v.first, v.count
        d_words = numbers(d["move"])[:h]
    before = p + d_words
    frame = table.get(Frame(before[w], before[w + 1], *before[-3:]), ABSENT)
    return Opening(
        int(d["row"]),
        len(p),
        w,
        h,
        int(d["frame"]),
        int(d["b"]),
        int(d["c"]),
        frame,
        first,
        count,
        before + p[:w],
    )


def requests(split: str) -> Iterator[tuple[Record, Seq]]:
    """Pass only the original requests and sealed outputs, no reference text."""
    with (DATA / f"{split}.requests").open(encoding="utf-8") as f:
        for row, d in zip(f, records(DATA / f"{split}.tsv"), strict=True):
            x = numbers(row)
            if (x[0], x[1]) != (int(d["row"]), int(d["cut"])):
                raise ValueError("Requests out of order")
            yield d, x[2 : x[1] + 2]


def generated(split: str, table: dict[Frame, int]) -> Iterator[Opening]:
    """Commit through the entire X, even across the original six-position limit."""
    for d, p in requests(split):
        vote = Vote(*numbers(d["move_vote"]))
        if use(vote):
            yield opening(table, d, p, vote)


def observed(split: str, table: dict[Frame, int]) -> Iterator[Opening]:
    """Issue requests only at the instant that X has become fully visible."""
    v = load(split)
    current = -1
    line: Seq = ()
    with (SOURCE / f"{split}.txt").open(encoding="utf-8") as source:
        for d, prefix in requests(split):
            row = int(d["row"])
            while current < row:
                current += 1
                line = tuple(v.encode(next(source)))
            k = len(prefix)
            w = int(d["w"])
            if line[k : k + w] == prefix[:w]:
                yield opening(table, d, prefix, None)


def read(split: str, kind: str) -> Iterator[Opening]:
    """Read only one side of the experiment."""
    with (OUT / f"{split}.{kind}").open(encoding="utf-8") as f:
        for line in f:
            yield Opening.parse(line)


def run(split: str) -> None:
    """Prepare generated and naturally supplied occurrences separately."""
    OUT.mkdir(parents=True, exist_ok=True)
    table = read_frames(DATA / "frames")
    for kind, iterator in (("generated", generated), ("observed", observed)):
        n = 0
        with (OUT / f"{split}.{kind}").open("w", encoding="utf-8") as f:
            for p in iterator(split, table):
                print(p.line(), file=f)
                n += 1
        print(kind, n)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
