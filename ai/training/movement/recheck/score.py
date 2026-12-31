"""Compare changes on the very same sentence and on matched words."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import starmap
from statistics import median
from typing import TYPE_CHECKING

from ai.training.movement.recheck.find import training
from ai.training.movement.recheck.panels import ARMS, BOTH, distance, groups
from ai.training.movement.recheck.read import HERE, ratings, summarize
from ai.training.movement.recheck.repeat_text import RECURRENCE

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.movement.recheck.find import Case
    from ai.training.movement.recheck.panels import Group

type Grades = dict[Case, str]
type Pair = tuple[Case, Case]


def paired(pairs: Sequence[Pair], marks: Grades) -> None:
    """Retain ties and disputes as well as gains and losses."""
    count = Counter((marks[a] == "rr", marks[b] == "rr") for a, b in pairs)
    print(
        len(pairs),
        "compared, both, plus only, minus only, neither",
        count[(True, True)],
        count[(True, False)],
        count[(False, True)],
        count[(False, False)],
    )


def rule(choices: dict[Case, int], pairs: Sequence[Pair], marks: Grades) -> float:
    """Count how often the preferred option is accepted, sharing credit on ties."""
    result = 0.0
    for a, b in pairs:
        if choices[a] == choices[b]:
            result += ((marks[a] == "rr") + (marks[b] == "rr")) / 2
        else:
            result += marks[a if choices[a] > choices[b] else b] == "rr"
    return result


def positions(pairs: list[Pair], marks: Grades) -> None:
    """Compare the two possible edits of the same moving word in context."""
    for a, b in pairs:
        if (
            a.arms() != BOTH
            or b.arms() == BOTH
            or a.direction == b.direction
            or a.sentence != b.sentence
            or a.at + (a.direction < 0) != b.at + (b.direction < 0)
        ):
            raise ValueError("Incorrectly paired directions")
    first = [a for a, b in pairs]
    second = [b for a, b in pairs]
    both = first + second
    for cases in [first, second]:
        summarize([marks[k] for k in cases])
    paired(pairs, marks)
    for arm in ARMS[:3]:
        print("Other", arm)
        paired([(a, b) for a, b in pairs if b.arms() == arm], marks)
    for direction in [-1, 1]:
        print("Move", direction)
        paired([(a, b) for a, b in pairs if a.direction == direction], marks)
    table = training()
    moving: dict[str, set[str]] = defaultdict(set)
    for (_, b), group in table.left.items():
        moving[b].update(group)
    controls = {
        "Both": {c: int(c.arms() == BOTH) for c in both},
        "Left": {c: -c.direction for c in both},
        "Right": {c: c.direction for c in both},
        "Either": dict.fromkeys(both, 0),
        "Product": {c: c.before * c.after for c in both},
        "Movers": {c: len(moving[c.change()[1]]) for c in both},
        "Shorter": {c: c.shorter for c in both},
        "Flanks": {c: int(c.donors >= 2) for c in both},
    }
    other = controls["Movers"]
    print("Opposed by the global number of movers")
    paired([(a, b) for a, b in pairs if other[b] > other[a]], marks)
    for name, turns in controls.items():
        print(
            name,
            "retained",
            rule(turns, pairs, marks),
            "preferred or tied",
            sum(turns[a] >= turns[b] for a, b in pairs),
            sum(turns[a] == turns[b] for a, b in pairs),
        )


def close(a: Case, b: Case) -> bool:
    """Match both signed edge counts to within a factor of two."""
    return all(
        max(x, y) <= 2 * min(x, y)
        for x, y in [(a.before, b.before), (a.after, b.after)]
    )


def matched(sets: list[Group], marks: Grades) -> None:
    """Compare the two binary observations, then check edge exposures."""
    for group in sets:
        if (
            tuple(v.arms() for v in group) != ARMS
            or len({v.change() for v in group}) != 1
        ):
            raise ValueError("Incorrect quartet")
    for j, arm in enumerate(ARMS):
        cells = [g[j] for g in sets]
        print(
            arm,
            "median counts and tokens",
            median(c.before for c in cells),
            median(c.after for c in cells),
            median(len(c.sentence) for c in cells),
        )
        summarize([marks[c] for c in cells])
    for name, j, k in [
        ("other movers", 2, 0),
        ("other movers given shorter", 3, 1),
        ("shorter", 1, 0),
        ("shorter given others", 3, 2),
        ("both versus neither", 3, 0),
    ]:
        pairs = [(g[j], g[k]) for g in sets]
        print(name, "median band distance", median(starmap(distance, pairs)))
        paired(pairs, marks)
        print("Within factor two")
        paired([(a, b) for a, b in pairs if close(a, b)], marks)
        print("Larger product on plus, equal, minus")
        for direction in [1, 0, -1]:
            paired(
                [
                    (a, b)
                    for a, b in pairs
                    if (
                        (a.before * a.after > b.before * b.after)
                        - (a.before * a.after < b.before * b.after)
                    )
                    == direction
                ],
                marks,
            )


def main() -> None:
    """Join text digests only after making and reading every choice."""
    sets = list(groups())
    codes = {c: c.display().code() for g in sets for c in g}
    if len(codes) != sum(map(len, sets)) or len(codes) != len(set(codes.values())):
        raise ValueError("Duplicate edit")
    votes = ratings(HERE / "contrast.tsv", set(codes.values()))
    marks = {c: votes[tag] for c, tag in codes.items()}
    positions([(g[0], g[1]) for g in sets if len(g) == 2], marks)
    matched([g for g in sets if len(g) == 4], marks)
    stats: Counter[tuple[bool, bool]] = Counter()
    with RECURRENCE.open(encoding="utf-8") as f:
        for c, line in zip(codes, f, strict=True):
            key, _, _, _, n, *_ = line.split()
            if key != c.key():
                raise ValueError("Reordered recurrence checks")
            stats[(int(n) > 0, marks[c] == "rr")] += 1
    print("Recurring and accepted", stats)


if __name__ == "__main__":
    main()
