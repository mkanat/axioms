"""Check the two orders, changed origins and real independent continuations."""

from __future__ import annotations

import argparse
from collections import Counter
from contextlib import ExitStack
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.shapes.compose import (
    NAME,
    NEXT,
    ORDERS,
    PAIRS,
    ROLES,
    chain,
)
from ai.training.simple.shapes.probe import Tally
from ai.training.simple.shapes.rows import ARTICLES, SIMPLE, TASKS, WORK, bodies, pairs
from ai.training.simple.shapes.sheet import check, pages

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path
    from typing import TextIO

    from ai.training.simple.shapes.compose import Chain
    from ai.training.simple.shapes.rows import Words
    from ai.training.simple.shapes.sheet import Page


type Rendered = dict[str, Words]


def answers(ledger: TextIO, page: Page, end: str, *, split: bool) -> Rendered:
    """Verify every query and the expected number of units by operation."""
    if not (page.issue_one if split else page.issue_two):
        return {}
    key, source, *fields = ledger.readline().rstrip("\n").split("\t")
    if key != page.key or tuple(source.split()) != page.source(split=split):
        raise ValueError(f"Incorrect supplied text at {key}")
    out: Rendered = {}
    for name, field in zip(ROLES, fields, strict=True):
        if field:
            y = tuple(field.split())
            need = 2 if name in ORDERS else int(split and name in PAIRS)
            if y.count(end) != need or (name in NEXT and len(y) != 1):
                raise ValueError(f"Unexpected number of positions at {key}")
            out[name] = y
    return out


class Example(NamedTuple):
    """Only now add the held-out continuation and independent three-unit reference."""

    page: Page
    split: Rendered
    join: Rendered
    continuation: str | None
    three: Words | None


def extra(
    part: str, end: str, *, mirror: bool
) -> Iterator[tuple[str | None, Words | None]]:
    """Include every page. A missing comparison always misses an exact match."""
    if part == "prompts":
        for _ in pages(part, end, mirror=False):
            yield None, None
        return
    for _, a, b in pairs(SIMPLE, part):
        x, y = (b, a) if mirror else (a, b)
        u, v = bodies(x, end), bodies(y, end)
        word = u[1][0] if len(u) > 1 and u[1] else None
        triple = (*v[0], end, *v[1], end, *v[2]) if len(v) >= 3 else None
        yield word, triple


def read(part: str, end: str, *, mirror: bool) -> Iterator[Example]:
    """Open references only after verifying all submitted ledgers by digest."""
    folder = WORK / part / NAME
    tasks = TASKS[:2] if part == "prompts" else TASKS
    files = [folder / f"{t}.answers.tsv" for t in tasks]
    check(folder / "outputs.sha256", files)
    with ExitStack() as stack:
        first, second = [
            stack.enter_context(f.open(encoding="utf-8"))
            for f in (files[2:] if mirror else files[:2])
        ]
        for stream in (first, second):
            if stream.readline().split() != ["page", "text", *ROLES]:
                raise ValueError("Unknown methods")
        raw = pages(part, end, mirror=mirror)
        other = extra(part, end, mirror=mirror)
        for page, (word, three) in zip(raw, other, strict=True):
            x = answers(first, page, end, split=True)
            y = answers(second, page, end, split=False)
            yield Example(page, x, y, word, three)
        if first.readline() or second.readline():
            raise ValueError("Unexpected surplus decisions")


def swapped(x: Words, end: str) -> Words:
    """Move the third unit before the second and leave the first untouched."""
    a, b, c = bodies((*x, end), end)
    return (*a, end, *c, end, *b)


class Counts:
    """Keep construction, recovery and alternate word tests in separate populations."""

    def __init__(self, c: Chain) -> None:
        """Keep the earlier observed positions and the unaffected alternatives."""
        self.c = c
        self.n: Counter[str] = Counter()
        self.words = Tally("transported")
        self.phrases = Tally("transported")
        self.continuations = Tally("transported")

    def compare(self, x: Example) -> None:
        """Count all independent new origins before checking any comparison."""
        answers = x.split
        row = x.page.source(split=True)
        p = self.c.relative
        self.n["new_origin"] += 1
        w = answers["transported"][0]
        labels = set()
        if w not in self.c.echo.independent.vocabulary.words:
            labels.add("new_mass")
        if x.page.clean:
            labels.add("clean")
        if x.continuation is not None:
            labels.add("available")
            if x.continuation in row and self.c.echo.valid(x.continuation):
                labels.add("repeat")
        self.continuations.submit(
            labels, {r: r in answers and answers[r][0] == x.continuation for r in NEXT}
        )
        other = x.page.start
        if other is None:
            return
        i = p.old.locate(other)
        if i is None or not self.c.echo.valid(other[i]):
            return
        conditions = set(labels)
        current = row.index(p.new.mass)
        prior = other.index(p.old.mass)
        if current != prior:
            conditions.add("different_length")
        if row[:current] != other[:prior]:
            conditions.add("different_words")
        choices = list(self.c.f.split_options(other))
        hits = {r: r in answers and answers[r][0] == other[i] for r in NEXT}
        if len(choices) == 1:
            conditions.add("family")
            self.phrases.submit(conditions, hits)
        self.words.submit(conditions, hits)

    def steps(self, x: Example) -> None:
        """Count each available path and attempt its inverse with no access to the cuts."""
        one = x.page.source(split=True)
        y = x.split
        if "repeat" in y and "relocate" in y:
            self.n["both_operations"] += 1
        for role in ORDERS:
            if role not in y:
                continue
            output = y[role]
            fixed = role == "fixed"
            undo = self.c.recover(output, early=role.startswith("early"), fixed=fixed)
            blind = self.c.blind(output, fixed=fixed)
            self.n[role + "_ambiguous"] += len(blind) > 1
            self.n[role + "_blind"] += blind == {one}
            self.n[role + "_recovered"] += undo == one
            self.n[role + "_whole"] += output == x.three
        for role in ("early", "late"):
            if role in y:
                self.n[role + "_opening_changes"] += y[role] != y[role + "_signed"]
        if "early" in y and "late" in y:
            self.n["both_paths"] += 1
            self.n["same_up_to_order"] += swapped(y["early"], self.c.end) == y["late"]
            self.n["same_signed_up_to_order"] += (
                swapped(y["early_signed"], self.c.end) == y["late_signed"]
            )
            self.n["fixed_compatible"] += (
                "fixed" in y and self.c.recover(y["fixed"], early=False) == one
            )
        if "transported" in y:
            self.compare(x)

    def record(self, x: Example) -> None:
        """Record even pages on which no applicable change was discovered."""
        self.n["pages"] += 1
        if x.page.issue_one:
            self.n["split"] += 1
            self.n.update(x.split.keys())
            self.steps(x)
            self.n["three_available"] += x.three is not None
            if "transfer" in x.split:
                return_text = self.c.relative.join(x.split["transfer"])
                self.n["transfer_inverse"] += return_text == x.page.one
                self.n["transfer_whole"] += x.split["transfer"] == x.page.two
        if x.page.issue_two:
            self.n["join"] += 1
            self.n.update("join_" + k for k in x.join)
            if "transfer" in x.join:
                returned = self.c.relative.split(x.join["transfer"])
                self.n["join_transfer_inverse"] += returned == x.page.two
                self.n["join_transfer_whole"] += x.join["transfer"] == x.page.one

    def export(self, out: Path) -> None:
        """Record exact denominators for the full and restricted conditions."""
        out.mkdir(parents=True, exist_ok=True)
        with (out / "population.tsv").open("w", encoding="utf-8") as f:
            for key, n in sorted(self.n.items()):
                print(key, n, sep="\t", file=f)
        self.words.report(out / "old.tsv")
        self.phrases.report(out / "family.tsv")
        self.continuations.report(out / "future.tsv")
        print(out, self.n["both_paths"], self.words.groups["all"], flush=True)


def evaluate(c: Chain, part: str) -> None:
    """Run separate evaluations for both underlying publication orders."""
    for mirror in (False,) if part == "prompts" else (False, True):
        results = Counts(c)
        for x in read(part, c.end, mirror=mirror):
            results.record(x)
        results.export(WORK / part / NAME / ("mirror" if mirror else "main"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("part", nargs="+", choices=(*ARTICLES, "prompts"))
    args = parser.parse_args()
    writer = chain()
    for which in args.part:
        evaluate(writer, which)
