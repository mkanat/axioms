"""Test the eligibility and lexical evidence of the selected article contrasts."""

from __future__ import annotations

from collections import defaultdict
from itertools import product, starmap
from typing import TYPE_CHECKING, NamedTuple

from ai.training.descriptions.checks.reading.replay.sample import (
    WRITERS,
    digest,
    require,
)

if TYPE_CHECKING:
    from pathlib import Path

    from ai.training.descriptions.checks.reading.replay.sample import Sample, Source

METHODS = ("publisher", *WRITERS)
PANELS = ("visible", "absent", "additional")
type Frame = tuple[str, ...]
type Width = tuple[int, int]


class Contrast(NamedTuple):
    """One two-article task in canonical, alphabetical disputed-word order."""

    panel: str
    frame: Frame
    sides: tuple[Source, Source]
    exclusive: tuple[set[str], set[str]]
    width: Width
    alternatives: set[Width]

    def output(self, role: str, side: int) -> tuple[str, str]:
        """Retain cutoffs and abstentions on each side."""
        row = self.sides[side]
        return ("end", row.reference) if role == "publisher" else row.outputs[role]

    def margin(self, text: str) -> int:
        """Shared words cancel. Count distinct words exclusive to each paragraph."""
        words = set(text.split())
        return len(words & self.exclusive[0]) - len(words & self.exclusive[1])


def _pool(rows: list[Source], main: Sample, split: str) -> set[int]:
    excluded = {p.swap for p in main.values()} | {p.source.page for p in main.values()}
    reserved = [s for s in rows if s.page in excluded]
    ids = {s.qid for s in reserved if s.qid != "-"}
    prompts = {s.prompt.casefold() for s in reserved}
    keep: set[int] = set()
    for i in sorted(
        range(len(rows)), key=lambda k: digest("independent", split, rows[k].page)
    ):
        s = rows[i]
        text = s.prompt.casefold()
        if text and s.reference and s.qid not in ids and text not in prompts:
            keep.add(i)
            if s.qid != "-":
                ids.add(s.qid)
            prompts.add(text)
    return keep


def _prefix(a: list[str], b: list[str]) -> int:
    return next(
        (i for i, (x, y) in enumerate(zip(a, b, strict=False)) if x != y),
        min(len(a), len(b)),
    )


def _sites(
    paragraph: list[str],
    allowed: set[str],
) -> dict[tuple[str, str], list[int]]:
    slots: dict[tuple[str, str], list[int]] = defaultdict(list)
    for i, token in enumerate(paragraph):
        if token in allowed and token.isalpha():
            slots[(paragraph[i - 1], paragraph[i + 1])].append(i)
    return slots


def _flanks(
    x: list[str],
    y: list[str],
    allowed: tuple[set[str], set[str]],
) -> dict[tuple[int, int], Width]:
    # Start with the two immediate neighbors and find the longest common runs.
    # An empty sentinel at either end contributes at most one position.
    a, b = _sites(x, allowed[0]), _sites(y, allowed[1])
    widths = {}
    for neighbors in a.keys() & b.keys():
        for i, j in product(a[neighbors], b[neighbors]):
            left = _prefix(x[:i][::-1], y[:j][::-1])
            right = _prefix(x[i + 1 :], y[j + 1 :])
            if left + right >= 4:
                widths[(i, j)] = left, right
    return widths


def _frame(a: str, b: str, pos: int) -> tuple[Frame, str, str]:
    x, y = a.split(), b.split()
    require(len(x) == len(y) >= 2 and 0 <= pos < len(x), "Bad description width")
    first, second = x[pos], y[pos]
    x[pos] = y[pos] = ""
    require(
        x == y
        and first < second
        and first.isalpha()
        and second.isalpha()
        and first not in x
        and second not in x,
        "Invalid single-position contrast",
    )
    return tuple(x), first, second


def _validate(
    a: Source,
    b: Source,
    panel: str,
    positions: tuple[int, ...],
) -> Contrast:
    i, j, left, right, slot = positions
    frame, first, second = _frame(a.reference, b.reference, slot)
    x = ["", *a.prompt.casefold().split(), ""]
    y = ["", *b.prompt.casefold().split(), ""]
    exclusive = set(x) - set(y), set(y) - set(x)
    require(
        not set(frame).intersection(exclusive[0] | exclusive[1]),
        "Unequal support for fixed words",
    )
    if panel == "absent":
        require({first, second}.isdisjoint(x + y), "A disputed word is visible")
        allowed = exclusive
    else:
        require(
            first in exclusive[0] and second in exclusive[1],
            "A disputed word is missing or shared",
        )
        allowed = {first}, {second}
    widths = _flanks(x, y, allowed)
    require(widths.get((i, j)) == (left, right), "Unsupported flank claim")
    result = Contrast(
        panel, frame, (a, b), exclusive, (left, right), set(widths.values())
    )
    expected = int(panel != "absent")
    require(
        result.margin(a.reference) == -result.margin(b.reference) == expected,
        "Publisher lexical advantage changed",
    )
    return result


def _distance(u: Width, v: Width) -> tuple[int, ...]:
    return (
        abs(u[0] - v[0]) + abs(u[1] - v[1]),
        abs(sum(u) - sum(v)),
        -min(sum(u), sum(v)),
        -min(*u, *v),
    )


def _order(split: str, cases: list[Contrast]) -> None:
    visible, absent, extra = ([c for c in cases if c.panel == p] for p in PANELS)
    require(len(visible) == len(absent) <= 64 and len(extra) <= 64, "Bad panel sizes")
    expected = [p for pair in zip(visible, absent, strict=True) for p in pair]
    require(cases == expected + extra, "Wrong panel order")
    require(
        len({p.frame for p in visible + extra}) == len(visible) + len(extra),
        "Reused frame",
    )
    for cohort in (visible, extra):
        keys = [digest("frames", split, *p.frame) for p in cohort]
        require(keys == sorted(keys), "Wrong frame order")
    for v, a in zip(visible, absent, strict=True):
        require(v.frame == a.frame, "Unmatched wording frame")
        optimum = min(starmap(_distance, product(v.alternatives, a.alternatives)))
        require(
            _distance(v.width, a.width) == optimum,
            "Better alignment within selected articles",
        )
    for p in extra:
        optimum = max((sum(w), min(w)) for w in p.alternatives)
        require(
            (sum(p.width), min(p.width)) == optimum and optimum[0] >= 6,
            "Weak additional alignment",
        )


def contrasts(
    path: Path, split: str, rows: list[Source], main: Sample
) -> list[Contrast]:
    """Check the chosen pairs and all alternative sites within each chosen article pair."""
    header, *lines = path.read_text(encoding="utf-8").splitlines()
    require(
        header == "pair\tpanel\ta\tb\ti\tj\tleft\tright\tslot", "Unexpected pair fields"
    )
    eligible = _pool(rows, main, split)
    cases: list[Contrast] = []
    for i, line in enumerate(lines):
        key, panel, *fields = line.split("\t")
        a, b, *positions = map(int, fields)
        require(key == str(i) and panel in PANELS, "Invalid pair index")
        require(a != b and {a, b} <= eligible, "Reserved or unavailable source")
        eligible.difference_update((a, b))
        cases.append(_validate(rows[a], rows[b], panel, tuple(positions)))
    _order(split, cases)
    return cases
