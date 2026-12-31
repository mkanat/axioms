"""Select one exchange per article and check its local evidence and six displays."""

from __future__ import annotations

from collections import Counter
from itertools import permutations, product
from typing import TYPE_CHECKING, NamedTuple

from ai.training.simple.reading.audit.inputs import Item, corpus, draw

if TYPE_CHECKING:
    from ai.training.simple.reading.audit.inputs import Display, Opening, Pages, Panels

type Context = tuple[str | None, str | None]


class Case(NamedTuple):
    """One simple position and the two source positions chosen before training checks."""

    key: str
    pivot: int
    a: int
    b: int
    x: str
    y: str
    left: str
    right: str

    def contexts(self) -> tuple[Context, Context, Context]:
        """Reserve None for a wildcard and the empty string for a boundary."""
        return (self.left, self.right), (self.left, None), (None, self.right)

    def display(self, row: Opening, support: str) -> Item:
        """Render the two-by-three crossing with the suffix clipped before a recurrence."""
        simple = row.simple.casefold().split(" ")
        source = row.source.casefold().split(" ")
        prefix = simple[: self.pivot]
        tail = simple[self.pivot + 1 :]
        end = min(
            [8, len(tail), *(tail.index(w) for w in (self.x, self.y) if w in tail)]
        )
        suffix = tail[:end] + (["…"] if end < len(tail) else [])
        options: dict[str, Display | None] = {}
        for variant, a, b in (
            ("original", self.x, self.y),
            ("exchange", self.y, self.x),
            ("withhold", "□", "□"),
        ):
            source[self.a], source[self.b] = a, b
            for label, value in (("x", self.x), ("y", self.y)):
                claim = " ".join([*prefix, f"⟦{value}⟧", *suffix])
                options[f"{variant}_{label}"] = " ".join(source), claim
        if len(set(options.values())) != 6:
            raise ValueError("Collapsed number intervention")
        return Item(self.key, support, options)


def choose(key: str, row: Opening) -> Case | None:
    """Enumerate ordered pairs in the source and find the first eligible target use."""
    if not row.clean or ".same." not in key or row.source.count(" ") >= 192:
        return None
    if set("⟦⟧□").intersection(row.simple + row.source):
        return None
    source = row.source.casefold().split(" ")
    simple = row.simple.casefold().split(" ")
    indices = [
        i
        for i, w in enumerate(source)
        if len(w) == 4 and w.isascii() and w.isdecimal() and source.count(w) == 1
    ]
    positions: list[tuple[int, int, int]] = []
    for a, b in permutations(indices, 2):
        if source[a] not in simple[:36]:
            continue
        k = simple.index(source[a])
        if source[b] not in simple[:k]:
            positions.append((k, a, b))
    if not positions:
        return None
    pivot, a, b = min(positions, key=lambda pos: draw("site", key, *pos))
    framed = ["", *simple, ""]
    return Case(
        key, pivot, a, b, source[a], source[b], framed[pivot], framed[pivot + 2]
    )


def support(cases: list[Case]) -> dict[Case, str]:
    """Look up only the requested contexts in equal-title Simple training."""
    wanted = {w for case in cases for w in (case.x, case.y)}
    matches: dict[Context, set[str]] = {
        q: set() for case in cases for q in case.contexts()
    }
    for row in corpus("train", "same", "simple.txt"):
        framed = ["", *row.casefold().split(" "), ""]
        for i, w in enumerate(framed):
            if w in wanted:
                left, right = framed[i - 1], framed[i + 1]
                for context in ((left, right), (left, None), (None, right)):
                    if context in matches:
                        matches[context].add(w)
    tags = {
        (True, True): "separate",
        (True, False): "left",
        (False, True): "right",
        (False, False): "neither",
    }
    out: dict[Case, str] = {}
    for case in cases:
        exact, before, after = ({case.x, case.y} <= matches[q] for q in case.contexts())
        out[case] = "both" if exact else tags[(before, after)]
    return out


def numbers(pages: Pages, *, disjoint: bool = False) -> Panels:
    """Replay the main priority rule and the four-cell supplementary challenge."""
    cases = [c for k, row in pages.items() if (c := choose(k, row))]
    strength = support(cases)
    print("Number pairs", len(cases), dict(Counter(strength.values())))
    rank = {"both": 0, "separate": 1, "left": 2, "right": 2, "neither": 3}
    ordinary = sorted(cases, key=lambda c: (rank[strength[c]], draw("swap", c.key)))[
        :48
    ]
    omit = set(ordinary) if disjoint else set()
    cells: dict[tuple[bool, bool], list[Case]] = {
        (a, b): [] for a, b in product((True, False), repeat=2)
    }
    for case in sorted(cases, key=lambda c: draw("balanced", c.key)):
        if strength[case] == "both" and case not in omit:
            cells[(case.a < case.b, case.x < case.y)].append(case)
    size = min(12, *map(len, cells.values()))
    challenge = [c for bucket in cells.values() for c in bucket[:size]]
    print("Balanced pool", list(map(len, cells.values())), "selected per cell", size)
    return {
        view: [c.display(pages[c.key], strength[c]) for c in selected]
        for view, selected in (("number", ordinary), ("balanced", challenge))
    }
