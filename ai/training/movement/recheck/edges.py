"""After scoring, ask whether the mover's new outside adjacency distinguishes edits."""

from __future__ import annotations

from collections import Counter, defaultdict
from typing import TYPE_CHECKING

from ai.training.movement.moves import Pair, rows
from ai.training.movement.recheck.find import PILOT, pages
from ai.training.movement.recheck.panels import groups
from ai.training.movement.recheck.read import HERE, ratings

if TYPE_CHECKING:
    from collections.abc import Iterable, Iterator

    from ai.training.movement.recheck.find import Case
    from ai.training.movement.recheck.panels import Group

type Outcomes = dict[Case, bool]


def edge(c: Case, mover: str = "") -> Pair:
    """Return only the newly adjacent outside pair containing the mover."""
    x, a, _, y = c.words()
    a = mover or a
    return (a, y) if c.direction > 0 else (x, a)


def pilot() -> Iterator[list[str]]:
    """Check coverage in extra books outside both the selection and later sets."""
    for book in pages()[:PILOT]:
        for _, words in book.paragraphs():
            yield [w.casefold() for w in words]


def observe(
    text: Iterable[list[str]], required: set[Pair]
) -> tuple[Counter[Pair], Counter[Pair]]:
    """Count the same ordered pairs at distances one and two within each row."""
    positions = (Counter[Pair](), Counter[Pair]())
    first = {a for a, _ in required}
    for row in text:
        for i, x in enumerate(row):
            if x not in first:
                continue
            for d, occurrences in enumerate(positions, 1):
                if i + d < len(row) and (key := (x, row[i + d])) in required:
                    occurrences[key] += 1
    return positions


def choose(
    group: Group, scores: dict[Case, int], ok: Outcomes
) -> tuple[int, int, float]:
    """Count tied and uniquely preferred sets and share credit on each tie."""
    best = max(scores[c] for c in group)
    preferred = [c for c in group if scores[c] == best]
    return (
        int(len(preferred) < len(group)),
        int(len(preferred) == 1),
        sum(ok[c] for c in preferred) / len(preferred),
    )


def evaluate(sets: list[Group], ok: Outcomes, text: Iterable[list[str]]) -> None:
    """Compare new signed position with its reverse and original distance."""
    needed = {edge(c) for c in ok}
    alternatives = {
        width: [g[0].change()[0] for g in sets if len(g) == width] for width in (2, 4)
    }
    extra = {edge(c, a) for g in sets for c in g for a in alternatives[len(g)]}
    once, twice = observe(text, extra | {(b, a) for a, b in needed})
    rules = {
        "New adjacency": {c: once[edge(c)] for c in ok},
        "Reverse": {c: once[edge(c)[::-1]] for c in ok},
        "Original distance": {c: twice[edge(c)] for c in ok},
        "Either": dict.fromkeys(ok, 0),
    }
    for width in (2, 4):
        print(width, "edits per group")
        cases = [g for g in sets if len(g) == width]
        for key, scores in rules.items():
            stats = [choose(g, scores, ok) for g in cases]
            print(
                key,
                "observed",
                sum(scores[c] > 0 for g in cases for c in g),
                "some preference, unique, retained",
                *(round(sum(v), 3) for v in zip(*stats, strict=True)),
            )

        # Try every other mover in this panel against all of the same outside
        # words. Change the lookup alone, leaving the judged text untouched.
        substitutions = [
            choose(g, {c: once[edge(c, a)] for c in g}, ok)
            for g in cases
            for a in alternatives[width]
            if a != g[0].change()[0]
        ]
        print(
            "Other movers mean preference, unique, retained",
            *(
                round(sum(v) / (len(cases) - 1), 3)
                for v in zip(*substitutions, strict=True)
            ),
        )


def pivots(sets: list[Group], ok: Outcomes) -> None:
    """Exchange preferred directions within the same ordered pairs of pivots."""
    by_pivot: dict[Pair, list[tuple[bool, bool, bool]]] = defaultdict(list)
    print(
        "Retentions per quartet",
        Counter(sum(ok[c] for c in g) for g in sets if len(g) == 4),
    )
    for g in sets:
        if len(g) != 2:
            continue
        left, right = sorted(g, key=lambda c: c.direction)
        by_pivot[(left.change()[1], right.change()[1])].append(
            (ok[left], ok[right], g[0].direction < 0)
        )
    total = retained = mixed = 0
    expected = 0.0
    for obs in by_pivot.values():
        n = len(obs)
        k = sum(prefer_left for _, _, prefer_left in obs)
        if k in {0, n}:
            continue
        total += n
        mixed += 1
        retained += sum(a if prefer_left else b for a, b, prefer_left in obs)
        expected += sum(k * a + (n - k) * b for a, b, _ in obs) / n
    print(
        mixed,
        "mixed pivot pairs",
        total,
        "choices",
        retained,
        "retained",
        expected,
        "expected",
    )


def main() -> None:
    """Use the existing judgments once for these exploratory comparisons."""
    sets = list(groups())
    codes = {c: c.display().code() for g in sets for c in g}
    grades = ratings(HERE / "contrast.tsv", set(codes.values()))
    ok = {c: grades[key] == "rr" for c, key in codes.items()}
    pivots(sets, ok)
    print("Discovery")
    evaluate(sets, ok, rows(0))
    print("First books", sum(b.size for b in pages()[:PILOT]))
    evaluate(sets, ok, pilot())


if __name__ == "__main__":
    main()
