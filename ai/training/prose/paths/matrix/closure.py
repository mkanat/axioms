"""Check exactly which literal paths can be supplied without changing M."""

from __future__ import annotations

from collections import Counter, defaultdict
from itertools import combinations_with_replacement, product
from typing import TYPE_CHECKING

from ai.training.prose.paths.finite import rights
from ai.training.prose.paths.matrix.measure import read, save
from ai.training.prose.paths.sample import MISSING, claims, committed, numbers, visible

if TYPE_CHECKING:
    from collections.abc import Iterator
    from pathlib import Path

    from ai.training.prose.paths.matrix.measure import Groups


def least[T](q: tuple[T, ...], r: tuple[T, ...], old: int, top: int) -> int:
    """First feasible width or one past the available interval."""
    v = old
    for i in range(1, len(r) + 1):
        step = q + r[:i]
        while v < len(q) and step[-1 - v :] == q[-1 - v :]:
            v += 1
            if v > top:
                return top + 1
    return v


def tally(
    counts: Counter[str],
    interval: tuple[int, int],
    width: int,
    *,
    literal: bool,
    full: bool,
) -> None:
    """Split compatibilities by ability to supply a maximal literal witness."""
    lower, top = interval
    if (literal and lower != width) or (full and lower > top):
        raise ValueError("Compatible rows contradict an existing possibility")
    counts["fixed"] += 1
    counts["literal"] += literal
    counts["add_same"] += not literal and lower == width
    counts["add_wider"] += width < lower <= top
    counts["blocked"] += lower > top
    counts["maximal"] += full
    counts["extra"] += lower <= top and not (literal or full)


def worlds(literal: set[str], compatible: set[str]) -> Iterator[set[str]]:
    """Add arbitrary subsets of compatible strings and all their substrings."""
    candidates = sorted(compatible - literal)
    for selected in product((False, True), repeat=len(candidates)):
        additions = tuple(
            s for s, keep in zip(candidates, selected, strict=True) if keep
        )
        yield literal | set(rights(additions))


def width(q: str, present: set[str]) -> int:
    """Longest visible suffix in a supplied set of compatible strings."""
    return max((k for k in range(1, len(q) + 1) if q[-k:] in present), default=0)


def small() -> Counter[str]:
    """Compare the interval against direct construction of every enlargement."""
    words = ["".join(w) for n in range(1, 4) for w in product("ab", repeat=n)]
    counts: Counter[str] = Counter()
    for rows in combinations_with_replacement(words, 3):
        literal = set(rights(rows))
        cells = {
            (a, b, i - j)
            for s in rows
            for i, a in enumerate(s)
            for j, b in enumerate(s)
        }
        compatible: set[str] = {
            s
            for s in words
            if all(
                (a, b, i - j) in cells for i, a in enumerate(s) for j, b in enumerate(s)
            )
        }
        additions = list(worlds(literal, compatible))
        counts["enlargements"] += len(additions)
        for q in words:
            old = width(q, literal)
            if not old:
                continue
            direct: dict[str, set[int]] = defaultdict(set)
            for present in additions:
                w = width(q, present)
                for t in present:
                    if t.startswith(q[-w:]):
                        direct[t[w:]].add(w)
            for r in words:
                counts["all"] += 1
                top = width(q + r, compatible) - len(r)
                a = least(tuple(q), tuple(r), old, top)
                if set(range(a, top + 1)) != direct[r]:
                    raise ValueError("Enlargement differs from projected interval")
                if top >= old:
                    tally(
                        counts,
                        (a, top),
                        old,
                        literal=q[-old:] + r in literal,
                        full=top == width(q, compatible),
                    )
    return counts


def report(base: Path, split: str, out: Path) -> None:
    """Evaluate theoretical enlargements without changing any evidence."""
    starts, text = (
        numbers(base / "prose" / split / name) for name in ("starts", "text")
    )
    groups: Groups = defaultdict(Counter)
    row = 0
    for item, prior in zip(read(out / "matrix"), claims(out / "claims"), strict=True):
        row, p = visible(starts, prior, row)
        if item.number != prior.i:
            raise ValueError("Different opening")
        if not item.one:
            continue
        q = tuple(text[starts[row] : p + 1])
        replies = (
            (text[p + 1],),
            tuple(text[p + 1 : min(starts[row + 1] - 1, p + 7)]),
            *(committed(x) for x in prior.trace),
        )
        for name, r, answer in zip(
            ("next", "six", "three_1", "joint_1"), replies, item.answers, strict=True
        ):
            if answer.matrix == MISSING:
                continue
            if len(r) != (1 if name == "next" else 6) or not all(r):
                raise ValueError("Missing real continuation")
            top = answer.matrix - len(r)
            if top < item.one:
                continue
            low = least(q, r, item.one, top)
            for clear in range(item.clear + 1):
                tally(
                    groups[(name, clear, "one")],
                    (low, top),
                    item.one,
                    literal=answer.literal >= item.one + len(r),
                    full=top == item.matrix,
                )
    save(
        out / "closure.tsv",
        groups,
        "writer clear start",
        "fixed literal add_same add_wider blocked maximal extra",
    )


if __name__ == "__main__":
    print(small())
