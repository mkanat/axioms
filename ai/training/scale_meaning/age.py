"""Test whether young fits a description better as part of a Collection."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from typing import TYPE_CHECKING, NamedTuple

from ai.training.meaning.run import equal_overlap, overlap, summary
from ai.training.scale_meaning.run import collect, immediate

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.scale_meaning.run import Frame, Scores, Window


class Record(NamedTuple):
    """Count single origins and pairs around a word or a two-word Collection."""

    uses: int
    single: Counter[Frame]
    joint: Counter[Frame]


def inventories(data: dict[str, list[Window]]) -> dict[str, Record]:
    """Align both outer edges of every requested Collection."""
    result: dict[str, Record] = {}
    for word, uses in data.items():
        result[word] = Record(len(uses), *immediate(uses))
        for modifier in ("young", "old"):
            expanded = [
                (book, "", before, after, "")
                for book, before, left, after, _ in uses
                if left == modifier
            ]
            result[f"{modifier} {word}"] = Record(len(expanded), *immediate(expanded))
    return result


def scores(a: Record, b: Record, k: int) -> Scores:
    """Pool observed uses across books and compare equal subsets."""
    return {
        "Pooled": overlap(a.joint.keys(), b.joint.keys()),
        "EqualBoth": equal_overlap(a.joint, a.uses, b.joint, b.uses, k),
        "EqualSingle": equal_overlap(a.single, a.uses, b.single, b.uses, k),
    }


def examine(
    rows: dict[str, Record], x: str, y: str, foil: str, *, trace: bool
) -> Iterator[tuple[str, str, int | None]]:
    """Return a tie for equal scores and an abstention for any missing Mass."""
    young, old, other = f"young {x}", f"old {x}", f"young {y}"
    if trace:
        print({s: rows[s].uses for s in (x, y, young, old, other)})
    questions = {
        "Alone": ("young", y, "young", x),
        "Age": (young, y, old, y),
        "Direction": (young, y, other, x),
        "Base": (x, y, x, foil),
        "Collection": (young, y, young, foil),
    }
    for question, names in questions.items():
        k = min(100, *(rows[w].uses for w in names))
        # The two identity comparisons use the same number of observations.
        if question in {"Base", "Collection"}:
            k = min(k, rows[young].uses, rows[x].uses)
        positive = scores(rows[names[0]], rows[names[1]], k)
        negative = scores(rows[names[2]], rows[names[3]], k)
        for method, p in positive.items():
            q = negative[method]
            if trace:
                print(question, method, names, k, f"{float(p):.4%}", f"{float(q):.4%}")
            yield question, method, (p > q) - (p < q) if k else None
    if rows[x].uses and rows[y].uses:
        j = Fraction(rows[other].uses, rows[y].uses)
        base = Fraction(rows[young].uses, rows[x].uses)
        yield "Alone", "Precedes", (j > base) - (j < base)
    else:
        yield "Alone", "Precedes", None


def origin_check(rows: dict[str, Record], tests: list[list[str]]) -> None:
    """Apply the same Precedes comparison to every observed signed origin."""
    won: Counter[Frame] = Counter()
    lost: Counter[Frame] = Counter()
    origins: set[Frame] = set()
    total = len(tests) * 2
    for a, b, c, d in tests:
        for x, y in ((a, b), (c, d)):
            base, other = rows[x], rows[y]
            for origin in base.single.keys() | other.single.keys():
                origins.add(origin)
                first = other.single[origin] * base.uses
                second = base.single[origin] * other.uses
                won[origin] += first > second
                lost[origin] += first < second
    for side in ("-", "+"):
        for name in ("young", "old", "the"):
            wins, losses = won[(side, name)], lost[(side, name)]
            counts = Counter({1: wins, -1: losses, 0: total - wins - losses})
            print("Origin", side, name, summary(counts))
        positions = [p for p in origins if p[0] == side]
        best = sorted(positions, key=lambda p: (-won[p], p[1]))
        print(
            side,
            len(positions),
            "observed origins,",
            sum(won[p] + lost[p] == total for p in positions),
            "without ties. Most strict wins",
            [(p[1], won[p]) for p in best[:5]],
        )


def main() -> None:
    """Use the intended correspondence only to set the scoring questions."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", action="store_true")
    parser.add_argument(
        "--origins",
        action="store_true",
        help="Compare other immediate origins to young.",
    )
    parser.add_argument(
        "--wiki", action="store_true", help="Repeat the PG-19 questions on WikiText."
    )
    args = parser.parse_args()
    path = Path(__file__).with_name("age.txt")
    tests = [line.split() for line in path.read_text(encoding="utf-8").splitlines()]
    words = {"young"} | {w for row in tests for w in row}
    uses, _ = collect(words, pg19=not args.wiki)
    rows = inventories(uses)
    del uses
    outcomes: dict[tuple[str, str], Counter[int]] = defaultdict(Counter)
    missing: Counter[str] = Counter()
    for a, b, c, d in tests:
        for x, y, foil in ((a, b, d), (c, d, b)):
            for question, method, answer in examine(rows, x, y, foil, trace=args.trace):
                if answer is None and method == "Pooled":
                    missing[question] += 1
                outcomes[(question, method)][answer or 0] += 1
    print("Missing", missing)
    for key, counts in outcomes.items():
        print(*key, summary(counts))
    if args.origins:
        origin_check(rows, tests)


if __name__ == "__main__":
    main()
