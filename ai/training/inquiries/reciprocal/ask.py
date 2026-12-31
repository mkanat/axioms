"""Write the next question position from the visible Masses and answer spelling."""

from __future__ import annotations

import subprocess
from collections import Counter
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple, Self

from ai.training.inquiries.data import fold
from ai.training.inquiries.reciprocal.axis import shift
from ai.training.inquiries.reciprocal.rows import (
    STORE,
    Vocabulary,
    compile_sites,
    verify,
)

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from types import TracebackType

    from ai.training.inquiries.data import Words
    from ai.training.inquiries.reciprocal.axis import Origin


class Vote(NamedTuple):
    """Two counts among precisely the same set of aligned sites."""

    width: int
    n: int
    word: int
    spelling: int
    mass: int
    origin: int
    mark: int
    sites: int
    example: int

    def displacement(self) -> int:
        """Strictly more witnesses are necessary to replace the spelling."""
        return shift(self.mark) if self.sites > self.mass else 0


class Votes(NamedTuple):
    """Results of aligning by spelling and by positions respectively."""

    literal: Vote
    mapped: Vote

    def longer(self) -> Vote:
        """Prefer the mapped record in a tie."""
        return self.literal if self.literal.width > self.mapped.width else self.mapped


def passage(p: Words, q: Words, width: int) -> str | None:
    """Copy after a sufficiently long suffix in the passage without answer evidence."""
    if not q:
        return None
    prefix = fold(q)
    best = max(width, 1)
    offers: list[str] = []
    words = fold(p)
    for i in range(len(words) - 1):
        if words[i] != prefix[-1]:
            continue
        n = 1
        while n <= i and n < len(prefix) and words[i - n] == prefix[-n - 1]:
            n += 1
        if n > best:
            best = n
            offers = []
        if n == best:
            offers.append(p[i + 1])
    if not offers:
        return None
    counts = Counter(x.casefold() for x in offers)
    choice = max(counts, key=lambda x: counts[x])
    return next(x for x in offers if x.casefold() == choice)


def draw(a: Origin, v: Vote, c: str | None, change: int = 0) -> str | None:
    """Supply the chosen position or keep the elected spelling if unavailable."""
    d = v.displacement()
    if d:
        if change < 0:
            d = -d
        elif change:
            d += 1 if d > 0 else -1
        site = a.at(d)
        if site is not None:
            return site
    return c


CORE = ("spelling", "placement", "retain", "supply", "mapped", "mirror", "neighbor")
RULES = (*CORE, "copy")
LIMIT = 24


class Questioner:
    """Count all the votes in a long-lived process, with no evaluation information."""

    def __init__(self, folder: Path = STORE) -> None:
        """Read the vocabulary and launch one indexed search for the two rows."""
        if folder == STORE:
            verify(folder)
        self.labels = Vocabulary.read(folder)
        self.stack = ExitStack()
        self.proc = self.stack.enter_context(
            subprocess.Popen(
                [compile_sites(folder), folder / "rows"],
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                text=True,
            )
        )

    def __enter__(self) -> Self:
        """Return the open reader."""
        return self

    def __exit__(
        self,
        typ: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        """Close both pipes."""
        self.stack.close()

    def lookup(self, a: Origin, q: Words, *, sweep: bool = False) -> list[Votes]:
        """Ask once after q or at every prefix, including both endpoints."""
        fields = [int(sweep), len(q)]
        for x, d in zip(q, a.marks(q), strict=True):
            v = self.labels.label(x)
            fields.extend((v, d or v))
        stream, source = self.proc.stdin, self.proc.stdout
        if stream is None or source is None:
            raise RuntimeError("Reader not open")
        print(*fields, file=stream, flush=True)
        values = list(map(int, source.readline().split()))
        size = len(Vote._fields)
        stride = 2 * size
        if len(values) != stride * ((len(q) + 1) if sweep else 1):
            raise ValueError("Short response from question search")
        return [
            Votes(Vote(*values[j : j + size]), Vote(*values[j + size : j + stride]))
            for j in range(0, len(values), stride)
        ]

    def literal(self, v: Vote) -> str | None:
        """Keep empty string for End, None for abstention."""
        return self.labels.spelling[v.spelling] if v.n else None

    def choices(self, a: Origin, v: Votes) -> dict[str, str | None]:
        """Apply the interventions to the same two ballots."""
        best = v.longer()
        before = self.literal(v.literal)
        retained = self.literal(best)
        return {
            "spelling": before,
            "placement": draw(a, v.literal, before),
            "retain": retained,
            "supply": draw(a, best, retained),
            "mapped": draw(a, v.mapped, self.literal(v.mapped)),
            "mirror": draw(a, best, retained, -1),
            "neighbor": draw(a, best, retained, 1),
        }

    def ask(self, a: Origin, prefix: Words) -> dict[str, str | None]:
        """Ask for all the distinct methods at one prefix."""
        (votes,) = self.lookup(a, prefix)
        result = self.choices(a, votes)
        result["copy"] = (
            passage(a.passage, prefix, votes.literal.width) or result["spelling"]
        )
        return result

    def sweep(
        self, a: Origin, q: Words
    ) -> Iterator[tuple[Votes, dict[str, str | None]]]:
        """Return the replies at every cut without passing any following text."""
        for j, v in enumerate(self.lookup(a, q, sweep=True)):
            values = self.choices(a, v)
            values["copy"] = (
                passage(a.passage, q[:j], v.literal.width) or values["spelling"]
            )
            yield v, values
