"""Read sealed answers and recover their actual continuations without realigning."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.articles.lookup import mapped
from ai.training.revisions.spell.answer import METHODS
from ai.training.revisions.spell.initials import SIGNALS, STRINGS
from ai.training.revisions.spell.prefix import emit
from ai.training.revisions.spell.prepare import SOURCE
from ai.training.revisions.spell.produce import ACTIVE, ECHO

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.revisions.spell.initials import Alphabet
    from ai.training.revisions.spell.produce import Files
    from ai.training.revisions.spell.spelling import Words


def dates(split: str) -> dict[int, tuple[int, str]]:
    """Identify revisions that predate the earlier snapshot, for checking only."""
    dest = {}
    path = SOURCE / f"{'dev' if split == 'pilot' else split}.dates.tsv"
    with path.open(encoding="utf-8") as f:
        for line in f:
            page, revision, day = line.rstrip("\n").split("\t")
            category = (
                "early"
                if day < "2023-10-01"
                else "later"
                if day >= "2024-01-01"
                else "near_date"
            )
            dest[int(page)] = (int(revision), category)
    return dest


def leads(split: str) -> set[tuple[int, int]]:
    """Mark which of the paragraph pairs also occurs in the unconditional survey."""
    out = set()
    path = SOURCE / f"{'dev' if split == 'pilot' else split}.leads.tsv"
    with path.open(encoding="utf-8") as f:
        for line in f:
            _, _, a, b, _ = line.split("\t", 4)
            out.add((int(a), int(b)))
    return out


@dataclass(frozen=True, slots=True)
class Row:
    """A source reference, an earlier paragraph, the newer one and literal guesses."""

    r: int
    page: int
    revision: int
    old_row: int
    new_row: int
    old: Words
    new: Words
    origins: memoryview[int]

    def copy(self, cut: int) -> Words:
        """Read from the recorded position within this earlier paragraph."""
        i = (self.origins[cut] & (ACTIVE - 1)) - 1
        return emit(self.old, i) if i >= 0 else ()


class Cut(NamedTuple):
    """A question already answered in the indicated ledger."""

    row: Row
    j: int
    i: int
    body: list[str]

    @property
    def ref(self) -> Words:
        """The author's next Masses, including any earlier End."""
        return emit(self.row.new, self.j)

    def require(self, i: int, j: int) -> None:
        """Check physical origin against the independent series of literal positions."""
        if self.row.origins[j] != (ACTIVE | (i + 1)):
            raise ValueError((self.row.r, j, i, "Wrong origin"))


def rows(paths: Files) -> Iterator[Row]:
    """Check that the ledger covers every position, including before End."""
    starts = memoryview(mapped(paths.dest / "origins")).cast("I")
    total = 0
    with paths.source.open(encoding="utf-8") as src:
        for r, line in enumerate(src):
            page, rev, a, b, x, y = line.rstrip("\n").split("\t")
            old, new = tuple(x.split()), tuple(y.split())
            end = total + len(new) + 1
            yield Row(
                r, int(page), int(rev), int(a), int(b), old, new, starts[total:end]
            )
            total = end
    if len(starts) != total:
        raise ValueError("Missing literal requests")


class Ledger:
    """Make one pass through an ordered, possibly sparse ledger."""

    def __init__(self, path: Path) -> None:
        """Read the current row and cut order before any answer interpretation."""
        self.records = records(path)
        self.at = next(self.records, None)

    def for_row(self, row: Row) -> Iterator[Cut]:
        """Yield questions only on their own input rows."""
        while self.at and self.at[0] == row.r:
            _, j, i, body = self.at
            yield Cut(row, j, i, body)
            self.at = next(self.records, None)


def records(path: Path) -> Iterator[tuple[int, int, int, list[str]]]:
    """Read in increasing order and reject duplicate questions."""
    prev = (-1, -1)
    with path.open(encoding="utf-8") as src:
        for line in src:
            a, b, c, *rest = line.rstrip("\n").split("\t")
            here = (int(a), int(b))
            if here <= prev:
                raise ValueError(f"Duplicate or unordered question at {here}")
            prev = here
            yield here[0], here[1], int(c), rest


def boundary(q: Cut) -> dict[str, Words]:
    """Recover which methods applied this single change."""
    q.require(q.i, q.j)
    a, b, n, _, u, v, x, y, _, _, _, _, mask = q.body
    if (
        " ".join(q.row.old[int(a) : int(a) + len(u.split())]) != u
        or " ".join(q.row.new[int(b) : int(n) - 2]) != v
        or int(n) > q.j
        or " ".join(q.row.old[q.i : q.i + len(x.split())]) != x
    ):
        raise ValueError("Bad shared position")
    copy = q.row.copy(q.j)
    proposal = emit(q.row.old, q.i, len(x.split()), y)
    return {
        "copy": copy,
        **{
            k: proposal if bit == "1" else copy
            for k, bit in zip(ECHO, mask, strict=True)
        },
    }


def partial(q: Cut) -> dict[str, Words]:
    """Read complete words and check the revealed prefix is respected."""
    q.require(q.i, q.j)
    p, _, _, _, *choices = q.body
    out = {}
    for k, value in zip(METHODS, choices, strict=True):
        y = value[1:]
        if not y.startswith(p):
            raise ValueError(f"Earlier letters changed by {k}")
        out[k] = emit(q.row.old, q.i, int(value[0]), y)
    return out


def carry(q: Cut) -> dict[str, Words]:
    """Treat any previous discrepancy as a one-word replacement."""
    q.require(q.i - 1, q.j - 1)
    x, y = q.row.old[q.i - 1], q.row.new[q.j - 1]
    if x == y or q.body != [str(int(len(x) == len(y))), str(int(x[1:] == y[1:]))]:
        raise ValueError("Invalid replacement")
    same, glyph = q.body
    old, copy = emit(q.row.old, q.i), q.row.copy(q.j)
    return {
        "carry": old,
        "equal_length": old if same == "1" else copy,
        "same_tail": old if glyph == "1" else copy,
        "missing": copy or old,
        "matched": old if glyph == "1" and len(x) >= 3 else copy or old,
    }


def initial(q: Cut, alphabet: Alphabet) -> dict[str, Words]:
    """One or more successive changes can follow the visible one."""
    q.require(q.i - 1, q.j - 1)
    x, y, proposal, mask, *amounts = q.body
    old = q.row.old
    if x != old[q.i - 1] or y != q.row.new[q.j - 1] or not alphabet.counterpart(x, y):
        raise ValueError("Unavailable opening")
    stay = emit(old, q.i)
    if proposal and proposal != alphabet.exchange(stay[0]):
        raise ValueError("Invalid shift")
    changed = (proposal, *stay[1:]) if proposal else stay
    out = {"copy": q.row.copy(q.j), "follow": stay}
    for k, bit in zip(SIGNALS, mask or "0" * len(SIGNALS), strict=True):
        out[k] = changed if bit == "1" else stay
    for step, length in zip(STRINGS, amounts, strict=True):
        n = int(length)
        run = tuple(map(alphabet.exchange, stay[:n]))
        if len(run) != n or not all(run) or bool(n) != (out[step] != stay):
            raise ValueError("Unavailable feedback")
        out[step + "_run"] = run + stay[n:]
    return out
