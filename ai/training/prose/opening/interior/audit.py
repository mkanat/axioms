"""Replay complete 2023 outputs and sample new ties by direct Python overlays."""

from __future__ import annotations

import argparse
from struct import Struct
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.run import directories
from ai.training.prose.opening.ledger import (
    WRITTEN,
    Matrix,
    Text,
    decisions,
    mapped,
    numbers,
)
from ai.training.recurrence.interior.audit import (
    Donor,
    compare,
    expected,
    keep,
    leading,
    overlap,
    select,
    vote,
)
from ai.training.recurrence.interior.origins import ties
from ai.training.recurrence.interior.report import proposal
from ai.training.recurrence.interior.request import Request
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.opening.ledger import Decision, Tokens

SHARED = (
    "edge",
    "tie",
    "tie_mass",
    "tie_reverse",
    "tie_length",
    "tie_slide",
    "tie_either",
    "tie_deep",
    "tie_deep_mass",
    "tie_deep_reverse",
    "column",
    "column_mass",
    "column_both",
    "column_reverse",
)
EXTRA = ("mass_both", "mass_reverse", "equal", "equal_both", "equal_reverse")
NAMES = SHARED + EXTRA
SIZE = 12 + 7 * len(NAMES)
RECORD = Struct(f"<{SIZE}I")


class Ballot(NamedTuple):
    """A single eligible active tie, stored with training witnesses and replies."""

    number: int
    row: int
    cut: int
    width: int
    a: int
    z: int
    n: int
    top: int
    step: int
    best: int
    left: int
    right: int
    sites: Tokens
    replies: tuple[Tokens, ...]


def ballots(path: Path) -> Iterator[Ballot]:
    """Keep zero padding through the six positions."""
    start = 12 + len(NAMES)
    for x in RECORD.iter_unpack(mapped(path)):
        yield Ballot(
            x[0],
            x[1],
            x[2],
            x[3],
            x[4],
            x[5],
            x[6],
            x[7],
            x[8],
            x[9],
            x[10],
            x[11],
            x[12:start],
            tuple(x[i : i + 6] for i in range(start, SIZE, 6)),
        )


def earlier() -> None:
    """Match every request, selected training address and word in the earlier run."""
    _, folder, out = directories("earlier")
    matrix = Matrix(folder)
    raw = Sites()
    rows = ballots(out / "dev.ballots")
    n = 0
    for e in ties("dev"):
        q = e.q
        if q.matched <= q.literal and raw.raw[4 * q.first + 3] >= 6:
            continue
        b = next(rows)
        if (b.row, b.cut, b.width, b.a, b.z) != (
            q.row,
            q.cut,
            q.width,
            int(e.votes["a"]),
            int(e.votes["z"]),
        ):
            raise ValueError("Wrong trimmed opening")
        for i, k in enumerate(SHARED):
            index = int(e.votes[k].split()[-1])
            old = tuple(raw.raw[4 * index : 4 * index + 4])
            new = matrix.site(b.sites[i])
            value = proposal(raw, index, q.visible[: q.width], post=False)[0]
            if old != new[:4] or value + (0,) * (6 - len(value)) != b.replies[i]:
                raise ValueError((q.row, q.cut, k, "Changed address or reply"))
        n += 1
    if next(rows, None):
        raise ValueError("Unexpected additional openings")
    print(n, "earlier requests", n * len(SHARED), "matched votes")


def extra(x: Tokens, group: list[Donor], a: int, z: int) -> dict[str, int]:
    """Select equal amounts of Mass agreement before using signed positions."""
    p = x[a:-z]
    rows = leading(group)
    spans = {d.site: d.p[a:-z] for d in rows}
    mass: dict[int, Tokens] = {i: (overlap(p, y),) for i, y in spans.items()}
    equal = keep(rows, mass)
    dist: dict[int, Tokens] = {d.site: (-abs(len(x) - len(d.p)),) for d in equal}
    close = keep(equal, dist)
    picked = {"equal": vote(close).first}
    for name, step in (("both", 1), ("reverse", -1)):
        score = {i: compare(p, y[::step]) for i, y in spans.items()}
        picked["mass_" + name] = vote(keep(equal, score)).first
        picked["equal_" + name] = vote(
            keep(close, {i: v[:2] for i, v in score.items()})
        ).first
    return picked


class Replay(NamedTuple):
    """Join sampled decisions with text through the current opening."""

    train: Text
    matrix: Matrix
    target: Text
    one: memoryview[int]

    def direct(self, d: Decision, p: Tokens, w: int, ids: Tokens) -> dict[str, int]:
        """Redo the election with negative markers for opening positions."""
        items = []
        old = d.move
        symbols = tuple(range(-1, -1 - d.width, -1))
        for i in ids:
            s = self.matrix.site(i)
            text = tuple(self.train.row(s.row, s.cut)[s.width :])
            items.append(Donor(i, text, s.answer(self.train, symbols, d.width)))
        q = Request(
            d.number,
            d.row,
            d.cut,
            d.frame,
            d.width,
            d.left,
            d.right,
            w,
            d.original.sites,
            d.length,
            d.retained.sites,
            old.index,
            p,
        )
        selected, n, a, z = select(q, items)
        if n != q.matched or selected != items:
            raise ValueError("Changed donors")
        raw = expected(q, items)
        return {**{k: raw[k][-1] for k in SHARED}, **extra(p[d.width :], items, a, z)}

    def check_one(self, d: Decision, ids: Tokens, b: Ballot) -> None:
        """Compare all site identifiers and all answer positions on this sample."""
        p = tuple(self.target.row(d.row, d.cut))
        found = self.direct(d, p, self.one[8 * d.number], ids)
        for name, i, answer in zip(NAMES, b.sites, b.replies, strict=True):
            wanted = self.matrix.site(i).answer(self.train, p, d.width)
            if found[name] != i or wanted + (0,) * (6 - len(wanted)) != answer:
                raise ValueError((d.number, name, "Different decision"))


def check_file(folder: Path, out: Path, split: str) -> None:
    """Outside the active ties the override file must be byte-identical."""
    old = WRITTEN.iter_unpack(mapped(folder / f"{split}.primary"))
    new = WRITTEN.iter_unpack(mapped(out / f"{split}.tie"))
    stream = ballots(out / f"{split}.ballots")
    b = next(stream, None)
    for x, y in zip(old, new, strict=True):
        if b is not None and x[0] == b.number:
            if x[1:] != b.replies[0] or y != (x[0], *b.replies[1]):
                raise ValueError("Wrong override")
            b = next(stream, None)
        elif x != y:
            raise ValueError("Unexpected override")
    if b is not None:
        raise ValueError("Missing override")


def sample(split: str, kind: str) -> None:
    """Check a regular sample of all original ties with no new outcome access."""
    source, folder, out = directories(kind)
    one = numbers(source / "prose" / "literal" / f"{split}.one")
    train = Text(source / "links" / "index")
    target = Text(source / "prose" / split)
    replay = Replay(train, Matrix(folder), target, one)
    content = numbers(folder / f"{split}.ties")
    stream = ballots(out / f"{split}.ballots")
    b = next(stream, None)
    pos = seen = total = 0
    for d in decisions(folder / f"{split}.votes"):
        if (
            not d.move.tie
            or d.length >= d.cut - d.width
            or d.left + 3 >= d.cut - d.width
        ):
            continue
        size = d.retained.sites
        if tuple(content[pos : pos + 2]) != (d.number, size):
            raise ValueError("Wrong addresses in tie file")
        pos += 2
        if b is not None and d.number == b.number:
            if total % 317 == 0:
                replay.check_one(d, tuple(content[pos : pos + size]), b)
                seen += 1
            total += 1
            b = next(stream, None)
        pos += size
    if b is not None or pos != len(content):
        raise ValueError("Missing agreements")
    check_file(folder, out, split)
    print(
        kind,
        split,
        seen,
        "sampled from",
        total,
        "active ties",
        seen * len(NAMES),
        "votes verified",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    parser.add_argument(
        "--sample", choices=("full", "pilot", "earlier"), default="full"
    )
    args = parser.parse_args()
    if args.sample == "earlier":
        earlier()
    sample(args.split, args.sample)
