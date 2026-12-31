"""Ask whether roles still correspond after excluding every shared neighboring word."""

from __future__ import annotations

import argparse
import csv
from collections import Counter
from contextlib import ExitStack
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading import roles
from ai.training.simple.reading.corpus import DATA, SPLITS, fold, path, rows
from ai.training.simple.reading.decisions import literal

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.simple.reading.corpus import Key
    from ai.training.simple.reading.roles import (
        Article,
        Context,
        Correspondence,
        Matrix,
        Pair,
        Term,
    )

OUT = DATA / "unshared"
MAIN = "literal_extension"
METHODS = (
    "A",
    MAIN,
    "reverse_extension",
    "order_extension",
    "reveal_extension",
    "projected_extension",
    "anywhere",
    "occupancy",
)
PROBES = ("swapped", "repeated", "mirror", "unrelated_spelling", "familiar")
HEADER = ("row", "rule", "a", "b", "c", "d", "nonempty", "removed")


class Opening(NamedTuple):
    """Retain only words that cannot line up by literal spelling."""

    who: Key
    prompts: Pair
    sources: Pair
    removed: int

    @property
    def nonempty(self) -> int:
        """Report how many of the four contexts still have at least one word."""
        return sum(bool(row) for row in (*self.prompts, *self.sources))


def vocabulary(pair: Pair) -> set[str]:
    """Keep the set of spellings in these two contexts together."""
    return {w for row in pair for _, w in row if w.isalpha()}


def project(q: Article) -> Opening:
    """Remove shared spellings at all offsets, leaving the distances untouched."""
    shared = vocabulary(q.prompts) & vocabulary(q.sources)

    def keep(row: Context) -> Context:
        return tuple((i, w) for i, w in row if w.isalpha() and w not in shared)

    a, b, c, d = (*q.prompts, *q.sources)
    removed = sum(w in shared for seq in (a, b, c, d) for _, w in seq)
    question = Opening(q.who, (keep(a), keep(b)), (keep(c), keep(d)), removed)
    if not vocabulary(question.prompts).isdisjoint(vocabulary(question.sources)):
        raise ValueError("Shared identity after withholding")
    return question


def pages(part: str) -> list[Article]:
    """Use the same rule for discovering paired occurrences outside training."""
    with path(part, "same", "clean").open(encoding="utf-8") as f:
        clean = {int(line) for line in f}
    out = []
    for who, x, y in rows(part):
        if who.row in clean:
            pair = roles.example(who, fold(x), fold(y))
            if pair is not None:
                out.append(pair)
    return out


def unordered(q: Article) -> int | None:
    """Require all four origins to prefer the same literal assignment in B."""
    a, b = q.prompts
    x, y = q.sources
    return roles.reciprocal(
        (
            literal(a, x)["unordered"],
            literal(a, y)["unordered"],
            literal(b, x)["unordered"],
            literal(b, y)["unordered"],
        )
    )


def terms(row: Context, method: str) -> Context:
    """Remove order or spelling, or retain both signed offsets and words."""
    if method == "anywhere":
        return tuple((0, w) for _, w in row if w.isalpha())
    if method == "occupancy":
        return tuple((d, "") for d, w in row if w.isalpha())
    return tuple(t for t in row if t[1].isalpha())


def distinct(q: Article, crossed: int, mode: str) -> set[Correspondence]:
    """Allow each article to supply each observation at most once."""
    return {
        (t, u)
        for i in range(2)
        for t in terms(q.prompts[i], mode)
        for u in terms(q.sources[i ^ crossed], mode)
    }


@dataclass(slots=True)
class Table:
    """Observe both possible pairings on precisely the admitted articles."""

    mode: str
    agree: Counter[Correspondence] = field(default_factory=Counter)
    oppose: Counter[Correspondence] = field(default_factory=Counter)
    prior: Counter[Term] = field(default_factory=Counter)

    def add(self, q: Article, placement: int, *, original: bool) -> None:
        """Count a word's earlier uses separately from correspondence evidence."""
        self.agree.update(distinct(q, placement, self.mode))
        self.oppose.update(distinct(q, 1 - placement, self.mode))
        if original:
            self.prior.update(
                {
                    (d, w)
                    for row in (*q.prompts, *q.sources)
                    for d, w in row
                    if w.isalpha()
                }
            )

    def score(self, a: Context, b: Context, probe: str = "primary") -> int:
        """Count covered positions using only visible signed spellings."""
        yes, no = (
            (self.oppose, self.agree)
            if probe == "swapped"
            else (self.agree, self.oppose)
        )
        covered = []
        for left in a:
            for right in b:
                x, y = left[1], right[1]
                if probe == "unrelated_spelling" and (
                    x[:2] == y[:2] or x[-2:] == y[-2:]
                ):
                    continue
                if probe == "familiar" and min(self.prior[left], self.prior[right]) < 2:
                    continue
                key = (left, right)
                if self.mode == "occupancy":
                    key = ((left[0], ""), (right[0], ""))
                elif self.mode == "anywhere":
                    key = ((0, x), (0, y))
                elif probe == "mirror":
                    key = (left, (-right[0], y))
                support = yes[key]
                if support >= 2 and (probe == "repeated" or support > no[key]):
                    covered.append((left, right))
        return roles.coverage(covered).total

    def matrix(self, q: Opening, probe: str = "primary") -> Matrix:
        """Supply all four scores even when no pair is preferred."""
        a, b = q.prompts
        x, y = q.sources
        return (
            self.score(a, x, probe),
            self.score(a, y, probe),
            self.score(b, x, probe),
            self.score(b, y, probe),
        )


def choices(
    mode: str, known: list[Article], hidden: list[Article], assigned: dict[Key, int]
) -> Table:
    """Reuse the identical B admissions except for the stated second source."""
    out = Table(mode)
    for page in known:
        out.add(page, page.crossed, original=True)
    if mode != "A":
        for page in hidden:
            if page.who in assigned:
                target = assigned[page.who]
                if mode == "reverse_extension":
                    target = 1 - target
                elif mode == "order_extension":
                    target = 0
                elif mode == "reveal_extension":
                    target = page.crossed
                out.add(page, target, original=False)
    return out


def work(
    data: Table, opened: list[Opening]
) -> Iterator[tuple[int, str, int, int, int, int, int, int]]:
    """Write all main effects on the same questions."""
    for item in opened:
        matrix = data.matrix(item)
        yield item.who.row, data.mode, *matrix, item.nonempty, item.removed
        if data.mode == MAIN:
            for variant in PROBES:
                yield (
                    item.who.row,
                    variant,
                    *data.matrix(item, variant),
                    item.nonempty,
                    item.removed,
                )


def publish(parts: list[str], *, training: bool = False) -> None:
    """Publish position-only comparisons without the targets in the assignment files."""
    OUT.mkdir(parents=True, exist_ok=True)
    known, hidden = roles.train()
    transfer = {q.who: m for q in hidden if (m := unordered(q)) is not None}
    test = {part: [project(x) for x in pages(part)] for part in parts}
    projected: dict[Key, int] = {}
    print("Admitted by spelling", len(transfer), flush=True)
    with ExitStack() as stack:
        tables = {}
        for part in [*parts, *(["training"] if training else [])]:
            handle = stack.enter_context(
                (OUT / f"{part}.partial").open("w", encoding="ascii", newline="")
            )
            tables[part] = csv.writer(handle, delimiter="\t", lineterminator="\n")
            tables[part].writerow(HEADER)
        for mode in METHODS:
            admitted = projected if mode == "projected_extension" else transfer
            data = choices(mode, known, hidden, admitted)
            if mode == "A":
                for q in hidden:
                    item = project(q)
                    matrix = data.matrix(item)
                    if training:
                        tables["training"].writerow(
                            (q.who.row, mode, *matrix, item.nonempty, item.removed)
                        )
                    vote = roles.reciprocal(matrix)
                    if vote is not None:
                        projected[q.who] = vote
                print("Admitted after withholding", len(projected), flush=True)
            print(mode, len(data.agree), len(data.oppose), flush=True)
            for part, questions in test.items():
                tables[part].writerows(work(data, questions))
            del data
    for part in tables:
        (OUT / f"{part}.partial").replace(OUT / f"{part}.tsv")


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("parts", nargs="+", choices=SPLITS)
    cli.add_argument("--training", action="store_true")
    args = cli.parse_args()
    publish(args.parts, training=args.training)
