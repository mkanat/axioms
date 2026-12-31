"""Transfer further returns of Y from the same initial supporters."""

from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path
from struct import Struct
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import ROOT
from ai.training.prose.opening.following.records import answer, generated
from ai.training.prose.opening.following.replay import moving, six
from ai.training.prose.opening.ledger import DATA, PILOT, Matrix, Text, mapped, numbers

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.opening.following.records import Case
    from ai.training.prose.opening.ledger import Tokens

NAMES = ("carry", "late", "early", "shift", "every")
RECORD = Struct("<43I")


class Result(NamedTuple):
    """Selected second vote and the four additional controls."""

    number: int
    candidates: int
    origin: int
    votes: int
    tie: int
    h: int
    late_h: int
    early_h: int
    every_h: int
    repeated: int
    several: int
    every_votes: int
    literal_origin: int


class Record(NamedTuple):
    """Five whole replies in the same order for every nonterminal case."""

    result: Result
    replies: dict[str, Tokens]

    def pack(self) -> bytes:
        """Pad positions following End with zero."""
        values = list(self.result)
        for name in NAMES:
            reply = self.replies[name]
            values.extend(reply)
            values.extend([0] * (6 - len(reply)))
        return RECORD.pack(*values)


def read(path: Path) -> Iterator[Record]:
    """Recover the five sealed replies and check the lengths."""
    for r in RECORD.iter_unpack(mapped(path)):
        fields = Result._make(r[:13])
        replies = {
            k: answer(r[i : i + 6])
            for k, i in zip(NAMES, range(13, 43, 6), strict=True)
        }
        yield Record(fields, replies)


def markers(y: Tokens, tail: Tokens, width: int, *, repeat: bool) -> Tokens:
    """Replace the first or every complete Y and never rescan the output."""
    result: list[int] = []
    used = False
    pos = 0
    while len(result) < 6 and pos < len(tail):
        if (repeat or not used) and tail[pos : pos + len(y)] == y:
            used = True
            result.extend(range(-width, 0))
            pos += len(y)
        else:
            result.append(tail[pos])
            pos += 1
    return six(tuple(result))


def offset(proposal: Tokens) -> int:
    """Return six for a literal proposal and the first marked position otherwise."""
    return next((i for i, v in enumerate(proposal) if v < 0), 6)


def place(proposal: Tokens, x: Tokens) -> Tokens:
    """Insert the requested spelling only after choosing."""
    return tuple(x[v] if v < 0 else v for v in proposal)


class Choice(NamedTuple):
    """Earliest supporter and degree of agreement."""

    proposal: Tokens
    index: int
    votes: int
    tie: int


def choose(ballots: list[Tokens]) -> Choice:
    """Preserve original site order in ties among whole replies."""
    counts = Counter(ballots)
    proposal, n = counts.most_common(1)[0]
    tied = sum(v == n for v in counts.values()) > 1
    return Choice(proposal, ballots.index(proposal), n, int(tied))


class Votes:
    """The same training cursors feed the literal and moving decisions."""

    def __init__(self, width: int) -> None:
        """Reserve one sequence of votes per treatment."""
        self.width = width
        self.indices: list[int] = []
        self.literal: list[Tokens] = []
        self.moving: list[Tokens] = []
        self.every: list[Tokens] = []

    def add(self, i: int, y: Tokens, tail: Tokens) -> None:
        """Check first substitutions by a separate direct comparison of slices."""
        first = markers(y, tail, self.width, repeat=False)
        if first != moving(y, tail, self.width)[1]:
            raise ValueError("Different first substitution")
        self.indices.append(i)
        self.literal.append(six(tail))
        self.moving.append(first)
        self.every.append(markers(y, tail, self.width, repeat=True))

    def select(self, number: int, p: Tokens, baseline: Tokens) -> Record:
        """Keep the first X fixed even if a fresh alignment would change it."""
        x = p[: self.width]
        literal = choose(self.literal)
        if literal.proposal != baseline:
            raise ValueError(("Different literal continuation", number))
        main = choose(self.moving)
        every = choose(self.every)
        late = self.moving[literal.index]
        early = self.moving[0]
        start = -self.width
        r = Result(
            number,
            sum(start in row for row in self.moving),
            self.indices[main.index],
            main.votes,
            main.tie,
            offset(main.proposal),
            offset(late),
            offset(early),
            offset(every.proposal),
            sum(row.count(start) > 1 for row in self.every),
            every.proposal.count(start),
            every.votes,
            self.indices[literal.index],
        )
        return Record(
            r,
            {
                "carry": place(main.proposal, x),
                "late": place(late, x),
                "early": place(early, x),
                "shift": place(main.proposal, p[1 : 1 + self.width]),
                "every": place(every.proposal, x),
            },
        )


def events(folder: Path) -> Iterator[tuple[Case, Tokens, Tokens]]:
    """Read only the writer's previous input, output and training addresses."""
    sites = numbers(folder / "supporters")
    j = 0
    with (folder / "beyond.requests").open(encoding="ascii") as f:
        for case in generated(folder, "beyond"):
            number, n = sites[j : j + 2]
            indices = tuple(sites[j + 2 : j + 2 + n])
            j += n + 2
            d = case.d
            if (
                number != d.number
                or n != d.support
                or len(indices) != n
                or indices[0] != d.site
            ):
                raise ValueError("Different supporting sites")
            if not d.terminal:
                prefix = tuple(map(int, next(f).split()[3:]))
                if prefix[d.cut :] != case.block:
                    raise ValueError("Changed generated block")
                yield case, prefix, indices
        if j != len(sites) or next(f, None) is not None:
            raise ValueError("Unmatched first decisions")


def write(train: Text, matrix: Matrix, folder: Path) -> Iterator[Record]:
    """Read at most thirty training positions for six output positions."""
    for case, prefix, indices in events(folder):
        d = case.d
        votes = Votes(d.width)
        for i in indices:
            z = matrix.site(i)
            if z.step != d.h:
                raise ValueError("Misaligned first return")
            row = train.row(z.row)
            start = z.cut + d.g - d.width + z.width
            votes.add(i, tuple(row[: z.width]), tuple(row[start : start + 30]))
        yield votes.select(d.number, prefix, case.replies["pool"])


def run(source: Path, base: Path, split: str) -> None:
    """Publish only after every set of literal votes agrees."""
    train = Text(source / "links" / "index")
    matrix = Matrix(base)
    folder = base / "following" / split
    with TemporaryDirectory(dir=folder) as temporary:
        path = Path(temporary) / "carry.records"
        with path.open("wb") as f:
            for r in write(train, matrix, folder):
                f.write(r.pack())
        path.replace(folder / path.name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    parser.add_argument("--pilot", action="store_true")
    args = parser.parse_args()
    if args.pilot and args.split != "dev":
        parser.error("Pilot data are development only")
    run(
        PILOT if args.pilot else ROOT,
        DATA / "pilot" if args.pilot else DATA,
        args.split,
    )
