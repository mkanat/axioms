"""Unseal decisions and compare the two publications for evaluation only."""

from __future__ import annotations

import hashlib
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.corpus.encyclopedia import tokenize
from ai.training.simple.shapes.align import choose
from ai.training.simple.shapes.rows import (
    HERE,
    SIMPLE,
    TASKS,
    WORK,
    bodies,
    double,
    projects,
    singleton,
)
from ai.training.simple.shapes.write import ROLES, movement

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.simple.shapes.align import Alignment, Move
    from ai.training.simple.shapes.rows import Rows, Words
    from ai.training.simple.shapes.write import Answers


def check(path: Path, required: list[Path]) -> None:
    """Require an exact manifest of all requested answer tables."""
    submitted = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        code, table = line.split("  ", 1)
        if table in submitted:
            raise ValueError(f"Duplicate answer table {table}")
        submitted[table] = code
    if set(submitted) != set(map(str, required)):
        raise ValueError(f"Incomplete manifest {path}")
    for p in required:
        with p.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != submitted[str(p)]:
                raise ValueError(f"Answer table changed at {p}")


class Page(NamedTuple):
    """Hold two alternate renderings including openings too short to issue."""

    key: str
    one: Words | None
    two: Words | None
    start: Words | None
    issue_one: bool
    issue_two: bool
    clean: bool
    suspect: bool

    def source(self, *, split: bool) -> Words:
        """Fetch only a supplied opening."""
        row = self.one if split else self.two
        if row is None or not (self.issue_one if split else self.issue_two):
            raise ValueError(f"No query supplied at {self.key}")
        return row

    def other(self, *, split: bool) -> Words | None:
        """Use the first requested number of complete units even if too long to supply."""
        return self.two if split else self.one

    def placements(self, end: str) -> tuple[Alignment, ...]:
        """Keep tied placements separate and enforce the same entrance tests."""
        if not self.issue_one or not self.issue_two:
            return ()
        one = self.source(split=True)
        two = self.source(split=False)
        return choose(one, two, two.index(end))


def page(
    key: str, units: tuple[Rows, Rows], end: str, *, clean: bool, authored: bool
) -> Page:
    """Retain an evaluation flag for marks next to short or numeric tokens."""

    def folded(row: Words) -> Words:
        return tuple(x.casefold() for x in row)

    a, b = units
    one = folded(a[0]) if a else None
    first = folded(b[0]) if b else None
    two = folded((*b[0], end, *b[1])) if len(b) > 1 else None
    if authored and (len(a) != 1 or len(b) != 2):
        raise ValueError(f"Invalid supplied units at {key}")
    suspect = False
    if len(b) > 1 and b[0] and b[1]:
        prev, later = b[0][-1], b[1][0]
        suspect = (
            len(prev) <= 2
            or (prev.isnumeric() and later.isnumeric())
            or later[0].islower()
        )
    return Page(
        key,
        one,
        two,
        first,
        one is not None and (authored or singleton(one)),
        two is not None and (authored or double(b[0], b[1])),
        clean,
        suspect,
    )


def pages(part: str, end: str, *, mirror: bool) -> Iterator[Page]:
    """Read every paired article in this orientation or the independent authored rows."""
    if part == "prompts":
        if mirror:
            raise ValueError("No second publication")
        folder = HERE / "prompts"
        seen: set[str] = set()
        for (key, a), (other, b) in zip(
            projects(folder, split=True),
            projects(folder, split=False),
            strict=True,
        ):
            if key != other or key in seen:
                raise ValueError(f"Authored keys disagree at {key}")
            seen.add(key)
            yield page(
                key,
                (
                    bodies(tuple(tokenize(a).split()), end),
                    bodies(tuple(tokenize(b).split()), end),
                ),
                end,
                clean=True,
                authored=True,
            )
        return
    keep = set((SIMPLE / f"{part}.clean").read_text(encoding="ascii").splitlines())
    with (
        (SIMPLE / f"{part}.en.txt").open(encoding="utf-8", newline="\n") as ordinary,
        (SIMPLE / f"{part}.simple.txt").open(encoding="utf-8", newline="\n") as simple,
    ):
        for i, (first, second) in enumerate(zip(ordinary, simple, strict=True)):
            a, b = (second, first) if mirror else (first, second)
            yield page(
                str(i),
                (bodies(tuple(a.split()), end), bodies(tuple(b.split()), end)),
                end,
                clean=str(i) in keep,
                authored=False,
            )


class Trial(NamedTuple):
    """Record both sets of decisions for one pair in the original order."""

    article: Page
    split_answers: Answers
    join_answers: Answers
    places: tuple[Alignment, ...]

    def responses(self, *, split: bool) -> Answers:
        """Select the complete set of outputs or an empty map if no query was issued."""
        return self.split_answers if split else self.join_answers

    def local(self, *, split: bool) -> Move | None:
        """Use a unique local exchange as a reference."""
        if len(self.places) != 1:
            return None
        p = self.article
        return self.places[0].exchange(
            p.source(split=True), p.source(split=False), split=split
        )


def receive(
    f: TextIO, p: Page, end: str, names: tuple[str, ...], *, split: bool
) -> Answers:
    """Require one decision per requested opening, with the supplied text unchanged."""
    if not (p.issue_one if split else p.issue_two):
        return {}
    key, orig, *moves = f.readline().rstrip("\n").split("\t")
    text = p.source(split=split)
    if key != p.key or tuple(orig.split()) != text:
        raise ValueError(f"Bad request at {p.key}")
    proposals = dict(zip(names, map(movement, moves), strict=True))
    for m in proposals.values():
        if m is not None and m.apply(text).count(end) != int(split):
            raise ValueError(f"Wrong number of units at {key}")
    return proposals


def trials(
    part: str,
    end: str,
    *,
    mirror: bool,
    roles: tuple[str, ...] = ROLES,
    folder: str = "",
) -> Iterator[Trial]:
    """Require a prior digest of every output before reading comparison material."""
    tasks = TASKS[:2] if part == "prompts" else TASKS
    where = WORK / part / folder
    tables = [where / f"{task}.answers.tsv" for task in tasks]
    check(where / "outputs.sha256", tables)
    with ExitStack() as stack:
        left, right = [
            stack.enter_context(s.open(encoding="utf-8"))
            for s in (tables[2:] if mirror else tables[:2])
        ]
        for f in (left, right):
            if f.readline().rstrip("\n").split("\t") != ["page", "text", *roles]:
                raise ValueError("Unexpected writer names")
        for p in pages(part, end, mirror=mirror):
            a = receive(left, p, end, roles, split=True)
            b = receive(right, p, end, roles, split=False)
            yield Trial(p, a, b, p.placements(end))
        if left.readline() or right.readline():
            raise ValueError("Extra decisions")
