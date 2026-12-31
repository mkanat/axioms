"""Check implications of combining disjoint sets of literal voters."""

from __future__ import annotations

from typing import TYPE_CHECKING, NamedTuple

if TYPE_CHECKING:
    from ai.training.prose.scale.checks.records import Ballot, Words


class Proof(NamedTuple):
    """Column split is the first differing offset, or -1 for identical paths."""

    width: str
    split: int
    third: bool
    novel_whole: bool
    novel_column: bool


def split(a: Words, b: Words) -> int:
    """Find the length of the common elected path, including any End."""
    for i, (x, y) in enumerate(zip(a, b, strict=False)):
        if x != y:
            return i
    if len(a) != len(b):
        raise ValueError("Abrupt stop before End")
    return -1


def leaders(a: Ballot, b: Ballot, u: Ballot, *, column: bool) -> None:
    """Check bounds and tie implications at an identical positive width."""
    rule = "one_col" if column else "one"
    count = "first" if column else "whole"
    bit = 4 if column else 1
    va, vb, vu = (getattr(v.record, count) for v in (a, b, u))
    if not max(va, vb) <= vu <= va + vb:
        raise ValueError("Pooled support out of bounds")
    left, right, pooled = (v.issued[rule] for v in (a, b, u))
    if column:
        left, right, pooled = left[:1], right[:1], pooled[:1]
    if left == right:
        if left != pooled or vu != va + vb:
            raise ValueError("Unanimous leaders lost or nonadditive")
        if u.record.flags & bit and not (a.record.flags & bit and b.record.flags & bit):
            raise ValueError("A unique winner cannot become tied under agreement")


def check(a: Ballot, b: Ballot, u: Ballot) -> Proof:
    """Check the whole ballot and every step forced on the shared column path."""
    wa, wb = a.record.width, b.record.width
    if u.record.width != max(wa, wb):
        raise ValueError("Incorrect pooled width")
    if wa != wb:
        longer = a if wa > wb else b
        if u.record != longer.record:
            raise ValueError("Wider set of voters changed")
        for rule in ("one", "one_col", "history", "history_col"):
            if u.issued[rule] != longer.issued[rule]:
                raise ValueError(("Unexpected change at a wider match", rule))
        for rule, bit in (("short_one", 1), ("short_one_col", 4)):
            if (u.record.width == 1 or not u.record.flags & bit) and u.issued[
                rule
            ] != longer.issued[rule]:
                raise ValueError(("Untied answer changed", rule))
        return Proof(
            "wider" if wa and wb else "only",
            -1,
            third=False,
            novel_whole=False,
            novel_column=False,
        )
    if not wa:
        return Proof("absent", -1, third=False, novel_whole=False, novel_column=False)
    if (
        u.record.sites != a.record.sites + b.record.sites
        or u.record.pages != a.record.pages + b.record.pages
    ):
        raise ValueError("Voters do not add")
    leaders(a, b, u, column=False)
    leaders(a, b, u, column=True)
    x, y, z = (v.issued["one_col"] for v in (a, b, u))
    index = split(x, y)
    before = len(x) if index < 0 else index
    if z[:before] != x[:before]:
        raise ValueError("Pooled column diverged before the first split")
    third = index >= 0 and z[index] not in {x[index], y[index]}
    new = u.issued["one"] not in {a.issued["one"], b.issued["one"]}
    return Proof("same", index, third, new, z not in {x, y})
