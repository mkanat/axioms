"""Read three anonymous locations from a single rephrasing or three jointly."""

from __future__ import annotations

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations, permutations
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.prompts import locations
from ai.training.prose.prompts.masked import TASKS
from ai.training.prose.prompts.observe import record
from ai.training.prose.prompts.source import SLOTS, one_letter
from ai.training.prose.prompts.stream import digest

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.prose.prompts.locations import Locations
    from ai.training.prose.prompts.stream import Strings

OUT = TASKS / "assignments.tsv"
SEAL = TASKS / "assignments.json"
STYLES = ("direct", "mutual", "iterate", "joint")
type Scores = tuple[int, ...]
type Grid = tuple[tuple[Scores, ...], ...]
type Links = dict[tuple[str, str], Pair]
type Guess = tuple[frozenset[int], ...]
TIEBREAK = (
    "column",
    "suffix",
    "ordered",
    "signed",
    "shift",
    "edit",
    "prefix",
    "ending",
    "pieces",
    "article",
    "paragraph",
    "raw",
    "rotation",
)


class Pair(NamedTuple):
    """Read off the counts associated with a single distinguishing term."""

    articles: int
    article: int
    paragraph: int
    rotation: int


def evidence() -> Links:
    """Restore vocabulary order from the same masked statements used in the scan."""
    if json.loads((TASKS / "seal.json").read_text(encoding="utf-8")) != record(TASKS):
        raise ValueError("Counts changed")
    values: Links = {}
    with locations.LEXICAL.open(encoding="utf-8") as stream:
        for i, ((x, y), line) in enumerate(
            zip(locations.pairs(locations.tasks()), stream, strict=True)
        ):
            idx, a, b, article, para, offset = map(int, line.split())
            if idx != i or not (
                0 <= para <= article <= min(a, b) and 0 <= offset <= min(a, b)
            ):
                raise ValueError("Bad lexical counts")
            values[(x, y)] = Pair(b, article, para, offset)
            values[(y, x)] = Pair(a, article, para, offset)
    return values


def same[T](left: tuple[T, ...], right: tuple[T, ...]) -> int:
    """Count a run agreeing from the first position."""
    for i, (x, y) in enumerate(zip(left, right, strict=False)):
        if x != y:
            return i
    return min(len(left), len(right))


def columns(q: Strings, row: Strings) -> int:
    """Compare signed positions relative to the requested name."""
    return sum(a == b for a, b in zip(q[::-1], row[::-1], strict=False))


def fixed(q: Strings, row: Strings) -> dict[str, int]:
    """Count shared Masses and shared placements under different origins."""
    one = set(q) & set(row)
    placements = Counter(
        i - j for i, x in enumerate(q) for j, y in enumerate(row) if x == y
    )

    def pairs(s: Strings) -> set[tuple[str, str, int]]:
        return {(s[i], s[j], j - i) for i, j in combinations(range(len(s)), 2)}

    a, b = pairs(q), pairs(row)
    return {
        "shared": len(one),
        "tokens": sum(placements.values()),
        "suffix": same(q[::-1], row[::-1]),
        "column": columns(q, row),
        "start": columns(q[::-1], row[::-1]),
        "reverse": columns(q, row[::-1]),
        "rotate": columns(q, (*row[1:], row[0])),
        "shift": max(placements.values(), default=0),
        "adjacent": sum(d == 1 for _, _, d in a & b),
        "signed": len(a & b),
        "ordered": len({(x, y) for x, y, _ in a} & {(x, y) for x, y, _ in b}),
        "reflected": len(a & {(y, x, d) for x, y, d in b}),
        "absolute": len(
            {(min(x, y), max(x, y), d) for x, y, d in a}
            & {(min(x, y), max(x, y), d) for x, y, d in b}
        ),
    }


def letters(x: str, y: str) -> dict[str, int]:
    """Examine the positions inside a Mass as subcollections."""
    a, b = tuple(x), tuple(y)
    return {
        "edit": int(one_letter(x, y)),
        "prefix": same(a, b),
        "ending": same(a[::-1], b[::-1]),
        "pieces": max(
            (
                same(a[i:], b[j:])
                for i, s in enumerate(a)
                for j, t in enumerate(b)
                if s == t
            ),
            default=0,
        ),
    }


def signals(x: str, y: str, p: Pair) -> dict[str, Fraction]:
    """For each cue word y, compare the fraction of its articles also showing x."""
    return {
        **{k: Fraction(v) for k, v in letters(x, y).items()},
        "article": Fraction(p.article, p.articles or 1),
        "paragraph": Fraction(p.paragraph, p.articles or 1),
        "rotation": Fraction(p.rotation, p.articles or 1),
        "raw": Fraction(p.article),
    }


def local(task: Locations, text: Strings, values: Links) -> list[dict[str, int]]:
    """Vote only on a unique strongest location for a word absent from the record."""
    inventory = task.unique()
    present = [fixed(text, row) for row in task.statements]
    names = (
        "prefix",
        "edit",
        "ending",
        "pieces",
        "article",
        "paragraph",
        "rotation",
        "raw",
    )
    for i, row in enumerate(present):
        row["unique"] = len(inventory[i].intersection(text))
        row.update(dict.fromkeys(names, 0))
    for x in sorted(task.unseen(text)):
        rivals = [{k: Fraction(0) for k in names} for _ in SLOTS]
        for i, terms in enumerate(inventory):
            for y in terms:
                for k, amount in signals(x, y, values[(x, y)]).items():
                    rivals[i][k] = max(rivals[i][k], amount)
        for k in names:
            high = max(t[k] for t in rivals)
            chosen = [i for i, t in enumerate(rivals) if t[k] == high]
            if len(chosen) == 1:
                present[chosen[0]][k] += 1
    return present


def ballots(task: Locations, values: Links) -> Iterator[tuple[str, Grid]]:
    """Keep the first criterion ahead of any tiebreak."""
    results = [local(task, text, values) for text in task.requests]
    rules: list[Strings] = [(k,) for k in results[0][0]]
    rules.extend(("shared", k) for k in TIEBREAK)
    rules.extend([("shared", "column", "paragraph"), ("shared", "pieces", "paragraph")])
    for rule in rules:
        yield (
            "+".join(rule),
            tuple(
                tuple(tuple(entry[k] for k in rule) for entry in line)
                for line in results
            ),
        )


def winners(votes: dict[int, Scores]) -> frozenset[int]:
    """Never use hidden ordering to break a tie."""
    largest = max(votes.values())
    return frozenset(k for k, n in votes.items() if n == largest)


def direct(grid: Grid) -> Guess:
    """Choose each location separately."""
    return tuple(winners(dict(enumerate(row))) for row in grid)


def mutual(grid: Grid, *, iterate: bool) -> Guess:
    """Remove unambiguous two-way links before asking the remaining questions."""
    taken = {}
    rows = set(SLOTS)
    cols = set(SLOTS)
    while rows:
        new = {}
        for i in rows:
            targets = winners({j: grid[i][j] for j in cols})
            if len(targets) == 1:
                j = next(iter(targets))
                if winners({k: grid[k][j] for k in rows}) == {i}:
                    new[i] = j
        if not new:
            break
        taken.update(new)
        if not iterate:
            break
        rows.difference_update(new)
        cols.difference_update(new.values())
    return tuple(
        frozenset((taken[i],)) if i in taken else frozenset(cols) for i in SLOTS
    )


def jointly(grid: Grid) -> Guess:
    """Compare all six bijections and retain every tied maximum."""
    data = {}
    for p in permutations(SLOTS):
        terms = [grid[i][p[i]] for i in SLOTS]
        data[p] = tuple(sum(xs) for xs in zip(*terms, strict=True))
    high = max(data.values())
    return tuple(frozenset(p[i] for p, v in data.items() if v == high) for i in SLOTS)


def solve(grid: Grid) -> tuple[Guess, ...]:
    """Report separate, reciprocal, iterated and complete decisions."""
    return (
        direct(grid),
        mutual(grid, iterate=False),
        mutual(grid, iterate=True),
        jointly(grid),
    )


def lines() -> Iterator[str]:
    """Store the full set of possible targets per question after each vote."""
    values = evidence()
    for q in locations.tasks():
        for name, grid in ballots(q, values):
            for mode, answer in zip(STYLES, solve(grid), strict=True):
                columns = ["".join(map(str, sorted(options))) for options in answer]
                yield "\t".join((q.code(), name, mode, *columns)) + "\n"


def signature() -> dict[str, str]:
    """Keep the same measurement seal as the word-pair test."""
    return {"observed": digest(TASKS / "seal.json"), "predicted": digest(OUT)}


if __name__ == "__main__":
    with OUT.open("w", encoding="utf-8") as f:
        f.writelines(lines())
    SEAL.write_text(
        json.dumps(signature(), sort_keys=True, indent=2) + "\n", encoding="utf-8"
    )
    print(digest(SEAL), "role choices")
