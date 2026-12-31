"""Replay the ballots in Python using direct sequence overlays and vote lists."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.recurrence.interior.request import KINDS, WORK, Request
from ai.training.recurrence.ledger import numbers, records
from ai.training.recurrence.structure.collect import Sites

if TYPE_CHECKING:
    from collections.abc import Iterator

    from ai.training.recurrence.ledger import Seq


class Donor(NamedTuple):
    """Describe one candidate with the opening removed and positional answer intact."""

    site: int
    p: Seq
    answer: Seq


class Result(NamedTuple):
    """Record the pool, winning count, tie and earliest contributor."""

    count: int
    votes: int
    tie: int
    first: int


def scope(s: Sites, q: Request) -> Iterator[int]:
    """Check the required face of each unextended training frame."""
    offset, n, _ = s.frames[q.frame]
    for i in range(offset, offset + n):
        r, cut, w, h = s.raw[4 * i : 4 * i + 4]
        if (not q.matched and h) or cut - w < q.b + q.c:
            continue
        a = s.starts[r]
        if tuple(s.text[a + w : a + w + q.b]) != q.visible[q.width : q.width + q.b]:
            continue
        if tuple(s.text[a + cut - q.c : a + cut]) == q.visible[-q.c :]:
            yield i


def donor(s: Sites, q: Request, i: int) -> Donor:
    """Locate a true recurrence directly in the training text."""
    r, cut, w, h = s.raw[4 * i : 4 * i + 4]
    z = s.starts[r]
    end = s.starts[r + 1]
    y = tuple(s.text[z : z + w])
    d = tuple(s.text[z + w : z + cut])
    reply = tuple(s.text[z + cut : min(end, z + cut + 6 + w)])
    step = next((j for j in range(6) if reply[j : j + w] == y), 6)
    if step != h:
        raise ValueError("Training return position mismatch")
    if not q.matched:
        return Donor(i, d, reply[w : w + 6])
    result = reply[:h] + tuple(range(-1, -1 - q.width, -1)) + reply[h + w :]
    return Donor(i, d, result[:6] if h < 6 else reply[:6])


def common(x: Seq, y: Seq) -> int:
    """Measure an exact contiguous Collection at the beginning."""
    return next(
        (i for i, (a, b) in enumerate(zip(x, y, strict=False)) if a != b),
        min(len(x), len(y)),
    )


def limits(x: Seq, y: Seq, q: Request) -> tuple[int, int]:
    """Extend each anchor independently without displacing the other."""
    n = min(len(x), len(y))
    return min(common(x, y), n - q.c), min(common(x[::-1], y[::-1]), n - q.b)


def weight(x: Seq, y: Seq) -> int:
    """Count matching positions with no extension past the shorter end."""
    return sum(a == b for a, b in zip(x, y, strict=False))


def compare(x: Seq, y: Seq) -> Seq:
    """Translate each sequence over the other in both directions."""
    left = weight(x, y)
    right = weight(x[::-1], y[::-1])
    forward = max((weight(x[i:], y) for i in range(len(x))), default=0)
    backward = max((weight(y[i:], x) for i in range(len(y))), default=0)
    return max(forward, backward), max(left, right), min(left, right)


def overlap(x: Seq, y: Seq) -> int:
    """Allow only as many copies of a spelling as either side can supply."""
    return (Counter(x) & Counter(y)).total()


def scores(p: Seq, d: Seq, a: int, z: int) -> dict[str, Seq]:
    """Store all comparison orders before any ballot is counted."""
    x = p[a:-z]
    y = d[a:-z]
    m = overlap(x, y)
    near = -abs(len(p) - len(d))
    both = compare(x, y)
    reverse = compare(x, y[::-1])
    return {
        "length": (near,),
        "mass": (m,),
        "left": (weight(x, y),),
        "right": (weight(x[::-1], y[::-1]),),
        "either": both[1:2],
        "slide": both[:1],
        "reflect": reverse[:1],
        "both": both,
        "reverse": reverse,
        "matched": (m, near),
        "matched_both": (m, near, *both[:2]),
        "matched_reverse": (m, near, *reverse[:2]),
        "deep_mass": (overlap(x[1:-1], y[1:-1]),),
        "deep_both": compare(x[1:-1], y[1:-1]),
        "deep_reverse": compare(x[1:-1], y[1:-1][::-1]),
    }


def vote(entries: list[Donor]) -> Result:
    """Use the earliest contributor among complete tied symbolic answers."""
    c = Counter(x.answer for x in entries)
    answer, n = c.most_common(1)[0]
    return Result(
        len(entries),
        n,
        int(sum(v == n for v in c.values()) > 1),
        next(x.site for x in entries if x.answer == answer),
    )


def keep(entries: list[Donor], values: dict[int, Seq]) -> list[Donor]:
    """Retain all maxima in original order."""
    top = max(values[x.site] for x in entries)
    return [x for x in entries if values[x.site] == top]


def leading(entries: list[Donor]) -> list[Donor]:
    """Retain only the complete replies with the largest count."""
    c = Counter(x.answer for x in entries)
    top = max(c.values())
    return [x for x in entries if c[x.answer] == top]


def column(entries: list[Donor], leaders: list[Donor]) -> list[Donor]:
    """Check every earlier prefix's support among the complete original group."""
    c = Counter(
        x.answer[:k] for x in entries for k in range(1, min(5, len(x.answer)) + 1)
    )
    seq = {x.site: tuple(c[x.answer[:k]] for k in range(1, 6)) for x in leaders}
    return keep(leaders, seq)


def replay(p: Seq, entries: list[Donor], a: int, z: int) -> dict[str, Result]:
    """Count the old and new groups without using the optimized aligner."""
    result = {"edge": vote(entries)}
    values = {x.site: scores(p, x.p, a, z) for x in entries}

    def retained(group: list[Donor], key: str) -> list[Donor]:
        if not p[a:-z]:
            return group
        return keep(group, {x.site: values[x.site][key] for x in group})

    for name in values[entries[0].site]:
        result[name] = vote(retained(entries, name))
    leaders = leading(entries)
    best = retained(leaders, "both")
    result["tie"] = vote(best) if p[a:-z] else result["edge"]
    for name in (
        "length",
        "mass",
        "either",
        "slide",
        "reverse",
        "deep_mass",
        "deep_both",
        "deep_reverse",
    ):
        key = "tie_deep" if name == "deep_both" else "tie_" + name
        result[key] = vote(retained(leaders, name))
    result["last"] = vote(leaders[-1:])
    result["same_count"] = vote(leaders[: len(best)])
    alt = column(entries, leaders)
    result["column"] = vote(alt)
    for name in ("mass", "both", "reverse"):
        result["column_" + name] = vote(retained(alt, name))
    if not result["edge"].tie or not p[a:-z]:
        for key in result:
            if key.startswith(("tie_", "column")) or key in {"last", "same_count"}:
                result[key] = result["edge"]
    return result


class Selection(NamedTuple):
    """The most closely matched edges and the interval outside all of them."""

    entries: list[Donor]
    total: int
    a: int
    z: int


def select(q: Request, items: list[Donor]) -> Selection:
    """Prefer an exact passage, then the greatest total extent of the edges."""
    p = q.visible[q.width :]
    lengths = {x.site: limits(p, x.p, q) for x in items}
    raw: dict[int, Seq] = {
        x.site: (int(p == x.p), min(len(p), len(x.p), sum(lengths[x.site])))
        for x in items
    }
    entries = keep(items, raw)
    a = max(lengths[x.site][0] for x in entries)
    z = max(q.literal, *(lengths[x.site][1] for x in entries))
    return Selection(entries, raw[entries[0].site][1], a, z)


def expected(q: Request, items: list[Donor]) -> dict[str, Seq]:
    """Reconstruct the complete record including all controls."""
    p = q.visible[q.width :]
    entries, n, a, z = select(q, items)
    out: dict[str, Seq] = {
        "index": (q.number,),
        "row": (q.row,),
        "cut": (q.cut,),
        "edges": (n,),
        "a": (a,),
        "z": (z,),
        "size": (len(p[a:-z]),),
    }
    out.update(replay(p, entries, a, z))
    if not q.matched:
        raw = replay(p, items, q.b, q.c)
        out["again"] = raw["edge"]
        for name in ("mass", "both", "reverse"):
            out["raw_" + name] = raw[name]
        values = {x.site: compare(p[q.b : -q.c], x.p[q.b : -q.c]) for x in items}
        out["raw_tie"] = vote(keep(leading(items), values))
    return out


def run(split: str) -> None:
    """Audit every 317th stored prefix and every 23rd stored later request."""
    sites = Sites()
    for kind in KINDS:
        path = WORK / f"{split}.{kind}"
        n = pool = 0
        step = 317 if kind == "prefix" else 23
        with path.open(encoding="utf-8") as f:
            for i, (line, row) in enumerate(
                zip(f, records(WORK / f"{split}.{kind}.votes"), strict=True)
            ):
                if i % step:
                    continue
                q = Request.parse(line)
                items = [donor(sites, q, index) for index in scope(sites, q)]
                actual = {k: numbers(v) for k, v in row.items()}
                if len(items) != q.pool or expected(q, items) != actual:
                    raise ValueError((kind, q.number, "Different election"))
                pool += len(items)
                n += 1
        print(
            split, kind, n, "checked requests", pool, "aligned observations", flush=True
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=("dev", "test"))
    run(parser.parse_args().split)
