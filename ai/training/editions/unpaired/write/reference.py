"""Check the source and every visible prefix before scoring any answers."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.editions.write.ledger import new_words
from ai.training.editions.write.run import END, WIDE

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.editions.unpaired.write.run import Job
    from ai.training.editions.write.run import Seq


class Row(NamedTuple):
    """Scoring-side full renderings of one passage."""

    book: str
    x: Seq
    y: Seq


class Question(NamedTuple):
    """One source and one of the verified target openings."""

    row: Row
    k: int
    clear: bool
    novel: bool

    @property
    def left(self) -> int:
        """Count actual target positions still to issue."""
        return len(self.row.y) - self.k

    def panels(self) -> Iterator[str]:
        """Separate zero, six and every nonempty prefix, with genuine suffix lengths."""
        k = self.k
        x, y = self.row.x, self.row.y
        if k > 0:
            yield "first"
            if self.left == 0:
                yield "stop"
                return
            yield "continue"
            if y[k][0].isalnum():
                yield "word"
                if y[k] not in x and y[k] not in y[:k]:
                    yield "new"
        yield from self.complete()
        if self.left < WIDE:
            return
        hard = (
            self.clear and self.novel and len(new_words(y[k : k + WIDE], x, y[:k])) >= 2
        )
        if k > 0:
            yield "six"
            if self.clear:
                yield "clear"
            if self.novel:
                yield "novel"
            if hard:
                yield "hard"
        if k in {0, WIDE}:
            part = "start" if k == 0 else "k6"
            yield part + "_six"
            if hard:
                yield part + "_hard"

    def complete(self) -> Iterator[str]:
        """Restrict complete continuations after six positions to substantial endings."""
        k = self.k
        x, y = self.row.x, self.row.y
        if k == 0 or (k == WIDE and self.left >= WIDE):
            part = "start" if k == 0 else "k6"
            yield part + "_full"
            if k == 0 and x != y:
                yield "start_changed"
            if len(new_words(y[k:], x, y[:k])) >= 2:
                yield part + "_two_new"


def evaluation(path: Path) -> dict[int, Row]:
    """Read the paired answers only on the scoring side."""
    rows = {}
    with path.open(encoding="utf-8") as f:
        for line in f:
            row, book, _, _, source, target = line.removesuffix("\n").split("\t")
            i = int(row)
            if i < 0 or i in rows or not source or not target:
                raise ValueError("Repeated row or empty evaluation text")
            rows[i] = Row(book, tuple(source.split()), tuple(target.split()))
    if not rows:
        raise ValueError("Empty evaluation file")
    return rows


def verified(job: Job, rows: dict[int, Row]) -> Iterator[Question]:
    """Reject missing, duplicate, mislabeled or misordered openings."""
    counts: dict[int, int] = defaultdict(int)
    flags: dict[int, int] = {}
    previous: tuple[int, Seq, Seq] | None = None
    with (
        (job.root / "positions.tsv").open(encoding="utf-8") as positions,
        job.requests.open(encoding="utf-8") as prompts,
    ):
        for address, query in zip(positions, prompts, strict=True):
            i, k, c, n = map(int, address.split("\t"))
            if i not in rows or counts[i] != k or k > len(rows[i].y):
                raise ValueError("Unknown or inconsistent request position")
            r = rows[i]
            x, prefix = r.x, r.y[:k]
            if query != " ".join(x) + "\t" + " ".join(prefix) + "\n":
                raise ValueError("Request differs from evaluation prefix")
            if previous is not None and (k, x, prefix) < previous:
                raise ValueError("Requests not in declared order")
            previous = (k, x, prefix)
            counts[i] += 1
            if (
                c not in {0, 1}
                or n not in {0, 1}
                or c != flags.setdefault(i, c)
                or (n and k + WIDE > len(r.y))
            ):
                raise ValueError("Inconsistent overlap or novelty flags")
            yield Question(r, k, bool(c), bool(n))
    if any(counts[i] != len(r.y) + 1 for i, r in rows.items()):
        raise ValueError("Incomplete requests")


FIRST, CONTINUE, SIX, FULL = range(4)
PANELS = {
    "first": FIRST,
    "word": FIRST,
    "new": FIRST,
    "stop": FIRST,
    "continue": CONTINUE,
    "six": SIX,
    "clear": SIX,
    "novel": SIX,
    "hard": SIX,
    "start_six": SIX,
    "start_hard": SIX,
    "start_full": FULL,
    "start_changed": FULL,
    "start_two_new": FULL,
    "k6_six": SIX,
    "k6_hard": SIX,
    "k6_full": FULL,
    "k6_two_new": FULL,
}


class Wanted(NamedTuple):
    """The opening length and exact answers needed for each comparison."""

    k: int
    first: str
    six: str
    full: str

    @classmethod
    def expected(cls, q: Question) -> Wanted:
        """Do not count End as a position when checking sixes."""
        rest = q.row.y[q.k :]
        six = " ".join(rest[:WIDE]) if len(rest) >= WIDE else ""
        full = " ".join((*rest, END)) if q.k in {0, WIDE} else ""
        return cls(q.k, rest[0] if rest else END, six, full)


class Masks:
    """Hold bit positions in original request order for intersections across conditions."""

    def __init__(self, n: int) -> None:
        """Allocate one bit per opening."""
        self.data = bytearray((n + 7) // 8)

    def add(self, i: int) -> None:
        """Record this request as eligible."""
        self.data[i >> 3] |= 1 << (i & 7)

    def packed(self) -> int:
        """Make one exact row set for intersection and counting."""
        return int.from_bytes(self.data, "little")


@dataclass
class Key:
    """All normalized answers and all panel memberships for a direction."""

    requests: list[Wanted]
    books: dict[str, int]
    panels: dict[str, int]

    @classmethod
    def read(cls, job: Job) -> Key:
        """Prepare the common answers once for all methods."""
        rows = evaluation(job.root / "evaluation.tsv")
        n = sum(len(r.y) + 1 for r in rows.values())
        requests = []
        books = {book: Masks(n) for book in sorted({r.book for r in rows.values()})}
        panels = {panel: Masks(n) for panel in PANELS}
        for i, q in enumerate(verified(job, rows)):
            requests.append(Wanted.expected(q))
            books[q.row.book].add(i)
            for name in q.panels():
                panels[name].add(i)
        return cls(
            requests,
            {k: v.packed() for k, v in books.items()},
            {k: v.packed() for k, v in panels.items()},
        )
