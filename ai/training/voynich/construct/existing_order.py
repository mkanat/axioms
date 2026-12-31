"""Run the training directory's actual ordering and letter-join solvers on EVA."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from concurrent.futures import ProcessPoolExecutor
from fractions import Fraction
from functools import cache
from multiprocessing import get_context
from pathlib import Path
from typing import TYPE_CHECKING

from ai.training.letters import join
from ai.training.ordering import run
from ai.training.ordering.orders import END, START, Orders, most, strongest

from .columns import Roles, part
from .data import PANELS, SOURCE, divide, lines
from .score import RESULTS, save

if TYPE_CHECKING:
    from .columns import Column
    from .data import Line, Rows
    from .score import Values


@cache
def solver(n: int) -> Orders:
    """Share the unmodified order masks across inventories of equal length."""
    return Orders(n)


class Projection:
    """Give the same solver projected signs and the exploratory votes."""

    def __init__(self, train: Rows) -> None:
        """Count symbols in the original rows separately from spelling projections."""
        self.roles = Roles(train)
        self.totals = Counter(w for row in train for w in row)
        self.totals["<"] = self.totals[">"] = len(train)
        self.parts: dict[int, Counter[str]] = {}
        for k in (-2, -1, 1, 2):
            self.parts[k] = Counter()
            for word, n in self.totals.items():
                self.parts[k][part(word, k)] += n

    def placement(self, col: Column, x: str, y: str) -> Fraction:
        """Use the existing count / rarer-participant rule on the two projections."""
        a, b = col.key(x, y)
        return Fraction(
            col.seen[(a, b)],
            min(self.parts[-col.width][a], self.parts[col.width][b]) or 1,
        )

    def compare(
        self, space: Orders, bag: Line, observed: set[tuple[str, str, int]]
    ) -> dict[str, int]:
        """Only this comparison adds sign projections to the original ordering test."""
        words = (*bag, "<", ">")
        edges = [(words[i], words[j], mask) for (i, j), mask in space.pairs.items()]
        counts: dict[str, int] = {}
        for col in (self.roles.one, self.roles.two):
            counts[f"parts{col.width}"] = strongest(
                space.all, ((self.placement(col, x, y), mask) for x, y, mask in edges)
            )
        votes = []
        for x, y, mask in edges:
            # Add a constant two votes per edge so all vote counts are nonnegative.
            votes.extend(
                [mask] * (2 + self.roles.one.vote(x, y) + self.roles.two.vote(x, y))
            )
        counts["contrast"] = most(space.all, votes)
        votes.extend(mask for x, y, mask in edges if (x, y) in self.roles.direct)
        named = (*bag, START, END)
        votes.extend(
            mask
            for (i, j, d), mask in space.gaps.items()
            if max(i, j) >= len(bag) and (named[i], named[j], d) in observed
        )
        counts["combined"] = most(space.all, votes)
        return counts


def order(training: Rows, held: Rows) -> list[Values]:
    """Follow ordering.run.measure, replacing punctuation-delimited rows by P loci."""
    distinct = list(
        dict.fromkeys(
            row
            for row in held
            if len(row) in run.LENGTHS and all(map(str.isalpha, row))
        )
    )
    bags = {tuple(sorted(r)) for r in distinct}
    copies, seen = run.audit(training, bags)
    trials = [row for row in distinct if tuple(sorted(row)) not in copies]
    stats: dict[str, run.Scores] = defaultdict(run.Scores)
    projection = Projection(training)
    for mode, names, counts in run.inventories(training, bags):
        for row in trials:
            bag = tuple(sorted(row))
            space = solver(len(row))
            winners: dict[str, int] = {}
            if mode == "direct":
                winners["pairs"], winners["joint"] = space.rank(
                    bag, counts, normalized=False
                )
                winners["normalized_pairs"], winners[mode] = space.rank(
                    bag, counts, normalized=True
                )
                winners.update(space.geometry(bag, seen, winners[mode]))
                winners.update(projection.compare(space, bag, seen))
            else:
                _, winners[mode] = space.rank(
                    tuple(names[w] for w in bag), counts, normalized=True
                )
            for label, mask in winners.items():
                stats[label].add(row, space.credit(bag, row, mask))
    return [
        (
            method,
            len(distinct),
            s.n,
            s.nonempty,
            s.admitted,
            s.tied,
            s.unique_hits,
            f"{s.credit:.9f}",
            s.words,
            f"{s.slots:.9f}",
        )
        for method, s in sorted(stats.items())
    ]


def letters(training: Rows, held: Rows) -> list[Values]:
    """Give a never-observed bag of letters to the unchanged Collection join."""
    data = join.Evidence(training)
    novel = sorted(
        {
            w
            for row in held
            for w in row
            if w.isalpha() and join.bag(w) not in data.words
        }
    )
    embedded = join.fragments(data.counts)
    result: dict[str, Counter[str]] = defaultdict(Counter)
    credit: dict[str, dict[str, float]] = defaultdict(
        lambda: defaultdict[(str, float)](float)
    )
    for word in novel:
        letters = join.bag(word)
        patterns = join.join(data, letters)
        first = join.one_side(data, letters, join.START)
        last = join.one_side(data, letters, join.END)
        choices = {
            "first": join.credit(word, first),
            "last": join.credit(word, last),
            "joint": join.credit(word, patterns),
            "reverse": join.credit(word[::-1], patterns),
            "chance": 1 / join.orders(word),
        }
        source = "short" if len(word) < 4 else "embedded" if word in embedded else "new"
        for group in ("all", source, str(len(word))):
            result[group]["n"] += 1
            result[group]["unique"] += int(choices["joint"] == 1)
            result[group]["reached"] += int(choices["joint"] > 0)
            for k, v in choices.items():
                credit[group][k] += v
    return [
        (
            group,
            c["n"],
            c["unique"],
            c["reached"],
            *(
                f"{credit[group][k]:.9f}"
                for k in ("chance", "first", "last", "joint", "reverse")
            ),
        )
        for group, c in sorted(result.items())
    ]


def as_letters(training: Rows, held: Rows) -> tuple[Rows, Rows]:
    """Use an arbitrary one-to-one alphabet so the same code can join whole words."""
    names: dict[str, str] = {}

    def encode(rows: Rows) -> Rows:
        result: Rows = []
        for row in rows:
            token = "".join(names.setdefault(w, chr(0x4E00 + len(names))) for w in row)
            if not token.isalpha():
                raise ValueError("Alphabet exhausted")
            result.append((token,))
        return result

    return encode(training), encode([row for row in held if len(row) >= 3])


def evaluate(job: tuple[Path, str]) -> tuple[list[Values], list[Values], list[Values]]:
    """Supply no lexical labels, cases or outside punctuation."""
    path, panel = job
    train, test = divide(path, panel)
    a, b = lines(train), lines(test)
    return (
        [(panel, *r) for r in order(a, b)],
        [(panel, *r) for r in letters(a, b)],
        [(panel, *r) for r in letters(*as_letters(a, b))],
    )


def main() -> None:
    """Reproduce the two order comparisons."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=SOURCE)
    parser.add_argument("--out", type=Path, default=RESULTS)
    parser.add_argument("--jobs", type=int, default=1)
    args = parser.parse_args()
    with ProcessPoolExecutor(
        max_workers=args.jobs, mp_context=get_context("spawn")
    ) as pool:
        groups = list(pool.map(evaluate, [(args.source, p) for p in PANELS]))
    save(
        args.out / "existing-order.tsv",
        "panel method distinct cases nonempty admitted tied unique credit slots placed",
        (r for a, _, _ in groups for r in a),
    )
    for i, name in enumerate(("letters", "lines"), 1):
        save(
            args.out / f"existing-{name}.tsv",
            "panel group types unique reached chance first last joint reverse",
            (r for block in groups for r in block[i]),
        )


if __name__ == "__main__":
    main()
