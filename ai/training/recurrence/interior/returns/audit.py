"""Rebuild interior returns by direct substring enumeration at each permitted cut."""

from __future__ import annotations

import argparse
from collections import Counter
from dataclasses import dataclass
from typing import TYPE_CHECKING, NamedTuple

from ai.training.prose.literal.audit import binary
from ai.training.prose.literal.prior import EARLIER
from ai.training.recurrence.interior.report import cases, through_end
from ai.training.recurrence.interior.returns.alignment import Branch, Proposal
from ai.training.recurrence.interior.returns.witnesses import alphabet, choices
from ai.training.recurrence.interior.returns.write import ballots
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.interior.returns.witnesses import Choice
    from ai.training.recurrence.interior.returns.write import Ballot
    from ai.training.recurrence.ledger import Seq


def valid(a: Seq, letters: bytes) -> bool:
    """Check boundaries and minimum count of the whole proposed phrase."""
    return bool(
        a
        and min(a) > 0
        and letters[a[0]]
        and letters[a[-1]]
        and any(letters[t] == 2 for t in a)
    )


def distance(x: Seq, y: Seq) -> Branch:
    """Use a literal sequence of truth values looking outward on this side."""
    bits = [a == b for a, b in zip(x, y, strict=False)]
    first = bits.index(False) if False in bits else len(bits)
    return Branch(sum(bits), first, len(x) == len(y))


def returns(p: Choice, letters: bytes) -> Iterator[tuple[int, int, int]]:
    """Read every possible recurrent spelling directly from the training interval."""
    for j, t in enumerate(p.y):
        if t not in p.words[:6] or not letters[t]:
            continue
        for k in range(j + 1, min(len(p.y), j + 5) + 1):
            y = p.y[j:k]
            if valid(y, letters):
                for h in range(6):
                    if p.words[h : h + len(y)] == y:
                        yield j, len(y), h


def direct(p: Choice, letters: bytes) -> Iterator[Proposal]:
    """Independently truncate and overlay the two flanks of all permitted widths."""
    items = tuple(returns(p, letters))
    if not items or set(p.x).isdisjoint(p.y):
        return
    for i in range(len(p.x)):
        for k in range(i + 1, min(i + 5, len(p.x)) + 1):
            x = p.x[i:k]
            if not valid(x, letters):
                continue
            for j, v, h in items:
                a = distance(p.x[:i][::-1], p.y[:j][::-1])
                b = distance(p.x[k:], p.y[j + v :])
                if a.same + b.same > 0:
                    yield Proposal(i, k - i, j, v, h, a, b, x == p.y[j : j + v])


def rank(t: Proposal) -> Seq:
    """Minimize a sequence of costs, including the tie order."""
    adj = t.left.run + t.right.run
    support = t.left.same + t.right.same
    original = t.left.old + t.right.old
    return (
        -adj - (t.u if t.equal else 0),
        -support,
        -original,
        t.h,
        t.u + t.v,
        t.u,
        -t.i,
        -t.j,
    )


def permitted(t: Proposal) -> bool:
    """Require the retained displacement or a common bordering Mass on both sides."""
    return all(b.old or b.run > 0 for b in (t.left, t.right))


def output(p: Choice, t: Proposal | None) -> Seq:
    """Perform both replacements as explicit edits before truncating."""
    values = list(p.words)
    if t is not None:
        values[t.h : t.h + t.v] = p.x[t.i : t.i + t.u]
    return tuple(k if k >= 0 else p.q.visible[-1 - k] for k in values[:6])


def unpositioned(x: Seq, y: Seq) -> int:
    """Intersect counts without consulting the order on either side."""
    a = Counter(x)
    b = Counter(y)
    return sum(min(n, b[t]) for t, n in a.items())


def mass(p: Choice, t: Proposal) -> Seq:
    """Keep unpositioned quantities and the old displacements."""
    a = unpositioned(p.x[: t.i], p.y[: t.j])
    b = unpositioned(p.x[t.i + t.u :], p.y[t.j + t.v :])
    return (-a - b - t.u * int(t.equal), *rank(t)[2:])


def weaker(t: Proposal) -> Seq:
    """Prefer the largest total number of matches before the immediate flanks."""
    a = rank(t)
    return (a[1] - t.u * int(t.equal), -t.left.run - t.right.run, *a[2:])


def displaced(p: Choice, r: Proposal, letters: bytes) -> dict[str, Proposal | None]:
    """Use the same occurrence while deliberately moving the source Collection."""
    end = len(p.x) - r.u
    offsets = [
        j for j in range(end + 1) if j != r.i and valid(p.x[j : j + r.u], letters)
    ]
    return {
        "rotate": r._replace(i=min(offsets, key=lambda j: (j - r.i) % (end + 1)))
        if offsets
        else None,
        "reflect": r._replace(i=end - r.i),
        "shift": r._replace(i=max(0, r.i + (-1 if r.i == end else 1))),
    }


def reference(p: Choice, items: list[Proposal], letters: bytes) -> dict[str, Seq]:
    """Resolve each contest with an independent priority ordering."""
    r = min(items, key=rank)
    k = min(items, key=weaker)
    m = min(items, key=lambda t: (rank(t)[2], *weaker(t)))
    w = min((t for t in items if t.u == t.v == 1), key=rank, default=None)
    held = list(filter(permitted, items))
    choose: dict[str, Proposal | None] = {
        "tie": None,
        "return": r if permitted(r) else None,
        "open": r,
        "old": m if permitted(m) else None,
        "position": k if permitted(k) else None,
        "position_open": k,
        "single": w if w and permitted(w) else None,
        "both": r if r.left.run * r.right.run else None,
        "anchor": r if permitted(r) and rank(r)[2] else None,
        "extra": r if permitted(r) and -rank(r)[1] > r.left.run + r.right.run else None,
        "closed": min(held, key=rank, default=None),
        "local": min(held, key=lambda t: (rank(t)[0], *rank(t)[2:]), default=None),
        "mass": min(held, key=lambda t: mass(p, t), default=None),
        "shift": None,
        "rotate": None,
        "reflect": None,
    }
    if permitted(r) and not r.equal:
        choose.update(displaced(p, r, letters))
    return {name: output(p, t) for name, t in choose.items()}


def check(p: Choice, s: Sites) -> None:
    """Derive the prior markers from the full training row, including any shrink."""
    q = p.q
    row, cut, width, _ = s.raw[4 * p.site : 4 * p.site + 4]
    y = tuple(s.text[s.starts[row] : s.starts[row + 1]])
    if p.y != y[width + p.a : cut - p.z] or p.x != q.visible[q.width + p.a : -p.z]:
        raise ValueError("Wrong interval")
    reply = list(y[cut:])
    step = next((k for k in range(6) if tuple(reply[k : k + width]) == y[:width]), 6)
    if step < 6:
        reply[step : step + width] = [-1 - i for i in range(q.width)]
    if p.words != tuple(reply[:10]) or step != p.step:
        raise ValueError("Wrong opening transfer")


class Availability(NamedTuple):
    """Count additional exact replies among all and among two-sided choices."""

    changed: bool
    held: bool


def available(p: Choice, items: list[Proposal], truth: Seq) -> Availability:
    """Exclude identity matches when measuring possible recoveries."""
    if output(p, None) == truth:
        return Availability(changed=False, held=False)
    any_hit = False
    for t in items:
        if output(p, t) == truth:
            any_hit = True
            if permitted(t):
                return Availability(changed=True, held=True)
    return Availability(any_hit, held=False)


@dataclass
class Count:
    """Total potential gains, measured only after the decisions are checked."""

    total: int = 0
    present: int = 0
    possible: int = 0
    restricted: int = 0
    gain: int = 0
    loss: int = 0

    def add(self, p: Choice, items: list[Proposal], v: Ballot, truth: Seq) -> None:
        """Count six real words and record gains and losses separately."""
        if len(truth) != 6 or 0 in truth:
            return
        a = available(p, items, truth)
        prior = v.output["tie"] == truth
        after = v.output["return"] == truth
        self.total += 1
        self.present += prior
        self.possible += a.changed
        self.restricted += a.held
        self.gain += after and not prior
        self.loss += prior and not after


def audit(split: str) -> None:
    """Recompute all placements at active requests and check omitted requests."""
    s = Sites()
    letters = alphabet(split)
    rows = ballots(split)
    v = next(rows, None)
    folder = EARLIER / "prose" / split
    text = binary(folder / "text")
    starts = binary(folder / "starts")
    c = Count()
    all_choices = written = total = 0
    for p in choices(split, s):
        all_choices += 1
        check(p, s)
        items = list(direct(p, letters))
        if not items:
            continue
        if v is None or p.q.number != v.details[0] or v.details[-3] != len(items):
            raise ValueError("Unexpected placements")
        selected = reference(p, items, letters)
        if selected != v.output:
            raise ValueError(
                (p.q.number, [k for k in selected if selected[k] != v.output[k]])
            )
        j = starts[p.q.row] + p.q.cut
        c.add(p, items, v, through_end(tuple(text[j : j + 6])))
        written += 1
        total += len(items)
        v = next(rows, None)
    if v is not None:
        raise ValueError("Unexpected later decision")
    print(
        split,
        all_choices,
        "checked cuts",
        written,
        "active openings",
        total,
        "checked placements",
    )
    print(c)


def baseline(split: str) -> None:
    """Independently match every earlier fixed Tie response from the original report."""
    stream = ballots(split)
    b = next(stream, None)
    n = 0
    for i, t in enumerate(cases(split)):
        if b and b.details[0] == i:
            if t.fixed.choices["tie"] != b.output["tie"]:
                raise ValueError("Different prior response")
            n += 1
            b = next(stream, None)
    if b is not None:
        raise ValueError("Unused response")
    print(split, n, "earlier responses verified")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    args = parser.parse_args()
    audit(args.split)
    baseline(args.split)
