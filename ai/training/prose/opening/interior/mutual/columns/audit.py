"""Replay the repeated comparison by explicitly enumerating matching pairs."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.opening.interior.mutual.columns.run import Choice, records
from ai.training.prose.opening.interior.mutual.ledger import MISSING
from ai.training.prose.opening.interior.resolve.run import pad
from ai.training.recurrence.interior.report import through_end

if TYPE_CHECKING:
    from collections.abc import Mapping

    from ai.training.prose.opening.interior.mutual.ledger import Menu
    from ai.training.prose.opening.ledger import Tokens

type Pair = tuple[int, int]
type Replies = Mapping[int, Tokens]


class Match(NamedTuple):
    """All labels participating in the leading pairs after the final comparison."""

    depth: int
    first: int
    top: int
    g: set[int]
    d: set[int]


def support(observed: set[Pair], mode: str) -> int:
    """Project the agreeing pairs onto either side, or count each pair."""
    if mode == "joint":
        return len(observed)
    if mode == "g":
        return len({j for _, j in observed})
    if mode == "d":
        return len({i for i, _ in observed})
    raise ValueError(mode)


def match(x: Replies, y: Replies, mode: str = "joint", width: int = 6) -> Match:
    """Track each pair separately, removing those failing to keep the lead."""
    result = Match(0, 0, 0, set(y), set(x))
    pairs = {(i, j) for i in x for j in y}
    for n in range(1, width + 1):
        grouped: dict[Tokens, set[Pair]] = defaultdict(set)
        for i, j in pairs:
            prefix = x[i][:n]
            if y[j][:n] == prefix:
                grouped[prefix].add((i, j))
        if not grouped:
            break
        best = max(support(rows, mode) for rows in grouped.values())
        leading = [rows for rows in grouped.values() if support(rows, mode) == best]
        pairs = set().union(*leading)
        result = Match(
            n,
            len(grouped) if n == 1 else result.first,
            len(leading) if n == 1 else result.top,
            {j for i, j in pairs},
            {i for i, j in pairs},
        )
    return result


def solo(x: Replies) -> set[int]:
    """Rank complete candidates by their vector of prefix counts."""
    if not x:
        return set()
    counts = Counter(v[:j] for v in x.values() for j in range(1, 7))
    keys = {i: tuple(counts[v[:j]] for j in range(1, 7)) for i, v in x.items()}
    best = max(keys.values())
    return {i for i, value in keys.items() if value == best}


def backwards(x: Tokens) -> Tokens:
    """Keep End and padding fixed while reversing the real words."""
    visible = through_end(x)
    if visible[-1]:
        return visible[::-1]
    return pad((*visible[:-1][::-1], 0))


def direct(m: Menu) -> Choice:
    """Select offers by independently retained prefixes and the original ordering."""
    a = {i: m.words(i) for i in range(m.h.a)}
    d = {i: x for i, x in a.items() if m.literal(i).outside != MISSING}
    g = {m.h.a + j: m.words(m.h.a + j) for j in range(m.h.g)}

    def priority(label: int) -> tuple[Tokens, int, int]:
        s = m.alignment(label - m.h.a)
        return s.score, s.count, -s.best

    def first(labels: set[int]) -> int:
        return min(labels, key=lambda i: m.literal(i).outside, default=0)

    x = match(d, g)
    modes = [
        x,
        match(d, g, "g"),
        match(d, g, "d"),
        match(d, g, width=1),
        match(a, g),
        match({i: backwards(v) for i, v in d.items()}, g),
    ]
    labels = [max(solo(g), key=priority), min(solo(a)), first(solo(d))]
    for i, s in enumerate(modes):
        literal = (min(s.d) if i == 4 else first(s.d)) if s.depth else 0
        labels.extend((max(s.g, key=priority), literal))
    return Choice(
        m.h.number, x.depth, x.first, x.top, len(x.g), len(x.d), tuple(labels)
    )


def audit(split: str) -> None:
    """Sample every depth and regularly spaced openings, including before End."""
    seen = checked = 0
    depths: Counter[int] = Counter()
    for j, (t, c, actual) in enumerate(records(split)):
        if not c.depth and (
            actual["joint"] != t.old.entry.answers[1] or actual["joint_d"] != t.old.one
        ):
            raise ValueError("Changed answer without any agreement")
        if c.depth and c.maxima == 1 and actual["joint"][0] != actual["first"][0]:
            raise ValueError("Lost a sole first position")
        if c.depth and actual["joint"][0] != actual["joint_d"][0] and c.maxima == 1:
            raise ValueError(
                "Opposite sides disagree on a uniquely chosen first position"
            )
        if j % 401 == 0 or depths[c.depth] < 24:
            expected = direct(t.menu)
            if expected != c:
                raise ValueError((c, expected))
            checked += 1
            depths[c.depth] += 1
        seen += 1
    print(
        split,
        seen,
        "complete votes",
        checked,
        "explicit pair enumerations",
        15 * checked,
        "labels",
    )
    print("checked by depth", *(depths[i] for i in range(7)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    audit(parser.parse_args().split)
