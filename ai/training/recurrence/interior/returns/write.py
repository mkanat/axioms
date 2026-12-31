"""Repeat an interior Collection only on the prior witness's signed evidence."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.interior.returns.alignment import (
    candidates,
    widths,
)
from ai.training.recurrence.interior.returns.witnesses import (
    HERE,
    alphabet,
    choices,
)
from ai.training.recurrence.ledger import numbers, records

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.interior.returns.alignment import (
        Proposal,
    )
    from ai.training.recurrence.interior.returns.witnesses import (
        Choice,
    )
    from ai.training.recurrence.ledger import Seq

RULES = (
    "tie",
    "return",
    "open",
    "old",
    "position",
    "position_open",
    "single",
    "both",
    "anchor",
    "extra",
    "closed",
    "local",
    "mass",
    "shift",
    "rotate",
    "reflect",
)
META = (
    "index",
    "row",
    "cut",
    "site",
    "i",
    "u",
    "j",
    "v",
    "h",
    "left",
    "right",
    "eligible",
    "covered",
    "other",
)


def adjacent(t: Proposal) -> bool:
    """Require both immediate matches to lie inside the two residuals."""
    return bool(t.left.run and t.right.run)


def covered(t: Proposal) -> bool:
    """On each side require a neighboring match or agreement at the old origin."""
    return (bool(t.left.run) or t.left.old) and (bool(t.right.run) or t.right.old)


def prior(t: Proposal) -> int:
    """Give unchanged Collections credit for all positions they preserve."""
    return t.u if t.equal else 0


def residual(t: Proposal) -> Seq:
    """Break remaining ties by position and width."""
    return -t.h, -t.u - t.v, -t.u, t.i, t.j


def near(t: Proposal) -> Seq:
    """Favor the longest unbroken agreement and then scattered agreement."""
    return (t.run + prior(t), t.support, t.old, *residual(t))


def position(t: Proposal) -> Seq:
    """Favor the total number of matches, with adjacent matches second."""
    return (t.support + prior(t), t.run, t.old, *residual(t))


def old(t: Proposal) -> Seq:
    """Prefer recurrence at the two old displacements."""
    return (t.old, *position(t)[:2], *residual(t))


def local(t: Proposal) -> Seq:
    """Drop scattered agreement from the ranking."""
    return (t.run + prior(t), t.old, *residual(t))


def shared(x: Seq, y: Seq) -> int:
    """Count only the multiset of shared Masses."""
    return (Counter(x) & Counter(y)).total()


def mass(p: Choice, t: Proposal) -> Seq:
    """Retain the side of each shared Mass but ignore its displacement."""
    left = shared(p.x[: t.i], p.y[: t.j])
    right = shared(p.x[t.i + t.u :], p.y[t.j + t.v :])
    return (left + right + prior(t), t.old, *residual(t))


def controls(
    p: Choice, t: Proposal, letters: bytes
) -> tuple[Proposal, Proposal | None, Proposal]:
    """Hold the chosen widths, donor word and return position fixed."""
    n = len(p.x) - t.u
    shifted = t.i + 1 if t.i < n else max(0, t.i - 1)
    rotated = None
    for delta in range(1, n + 1):
        i = (t.i + delta) % (n + 1)
        if t.u in widths(p.x, i, letters):
            rotated = t._replace(i=i)
            break
    return t._replace(i=shifted), rotated, t._replace(i=n - t.i)


def predictions(
    p: Choice, items: list[Proposal], letters: bytes
) -> dict[str, Proposal | None]:
    """Require the same interior support before comparing any of the alternatives."""
    top = max(items, key=near)
    pos = max(items, key=position)
    first = max(items, key=old)
    one = max((t for t in items if t.u == t.v == 1), key=near, default=None)
    held = [t for t in items if covered(t)]
    use = covered(top)
    shift, rotate, flip = controls(p, top, letters)
    return {
        "tie": None,
        "return": top if use else None,
        "open": top,
        "old": first if covered(first) else None,
        "position": pos if covered(pos) else None,
        "position_open": pos,
        "single": one if one and covered(one) else None,
        "both": top if adjacent(top) else None,
        "anchor": top if use and top.old else None,
        "extra": top if use and top.support > top.run else None,
        "closed": max(held, key=near, default=None),
        "local": max(held, key=local, default=None),
        "mass": max(held, key=lambda t: mass(p, t), default=None),
        "shift": shift if use and not top.equal else None,
        "rotate": rotate if use and not top.equal else None,
        "reflect": flip if use and not top.equal else None,
    }


class Ballot(NamedTuple):
    """Store a row of choices without the author's intended continuation."""

    details: Seq
    output: dict[str, Seq]

    def line(self) -> str:
        """Use tab-separated columns headed with the procedure names."""
        return "\t".join(
            [
                *map(str, self.details),
                *(" ".join(map(str, self.output[k])) for k in RULES),
            ]
        )


def ballots(split: str) -> Iterator[Ballot]:
    """Read the saved proposals in increasing request order."""
    for r in records(HERE / f"{split}.votes"):
        yield Ballot(tuple(int(r[k]) for k in META), {k: numbers(r[k]) for k in RULES})


def decide(p: Choice, items: list[Proposal], letters: bytes) -> Ballot:
    """Record the first retained decision and number of alternatives."""
    selected = predictions(p, items, letters)
    top = selected["open"]
    if top is None:
        raise ValueError("No best position")
    q = p.q
    stable = p.surface(p.words)
    x = top.changed(p)
    other = any(near(t)[:3] == near(top)[:3] and t.changed(p) != x for t in items)
    details = (
        q.number,
        q.row,
        q.cut,
        p.site,
        top.i,
        top.u,
        top.j,
        top.v,
        top.h,
        top.left.same,
        top.right.same,
        len(items),
        sum(map(covered, items)),
        int(other),
    )
    answers = {k: t.changed(p) if t else stable for k, t in selected.items()}
    return Ballot(details, answers)


def run(split: str) -> None:
    """Save decisions for all eligible interior returns without reading outcomes."""
    HERE.mkdir(parents=True, exist_ok=True)
    letters = alphabet(split)
    total = eligible = changed = intervals = 0
    with (HERE / f"{split}.votes").open("w", encoding="utf-8") as f:
        print(*META, *RULES, file=f, sep="\t")
        for p in choices(split):
            total += 1
            items = list(candidates(p, letters))
            if not items:
                continue
            v = decide(p, items, letters)
            print(v.line(), file=f)
            eligible += 1
            intervals += len(items)
            changed += int(v.output["return"] != v.output["tie"])
    print(
        split,
        total,
        "choices",
        eligible,
        "eligible",
        intervals,
        "placements",
        changed,
        "changes",
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
