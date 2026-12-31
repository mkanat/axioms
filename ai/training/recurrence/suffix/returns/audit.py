"""Audit the start and end alignment by enumerating complete spelling returns."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.recurrence.ledger import SOURCE, load, numbers, records
from ai.training.recurrence.suffix.audit import origins
from ai.training.recurrence.suffix.returns.write import OUTPUT

if TYPE_CHECKING:
    from collections.abc import Iterable, Sequence

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.openings import Vocab


class Result(NamedTuple):
    """A complete claim with negative numbers standing for copied positions."""

    votes: int
    tied: bool
    position: int
    donor: int
    offset: int
    phrase: Seq


def restore(claim: str, prompt: Seq) -> tuple[int, Result | None]:
    """Restore markers before comparing shifted continuations."""
    if claim == "-":
        return 0, None
    take, count, tied, first, donor, h, *output = numbers(claim)
    n = min(6 - h, take)
    if n:
        if tuple(output[h : h + n]) != prompt[:n]:
            raise ValueError("Wrong recipient text")
        output[h : h + n] = range(-1, -1 - n, -1)
    return take, Result(count, bool(tied), first, donor, h, tuple(output))


def legal(v: Vocab, prompt: Seq) -> Seq:
    """Find alphabetic opening boundaries without the C++ return search."""
    ids = [i for i, x in enumerate(prompt[:5], 1) if v.words[x].isalpha()]
    rare = [
        i
        for i in ids
        if (x := prompt[i - 1]) >= v.first_new or v.counts[x + 1] - v.counts[x] < 100000
    ]
    return tuple(i for i in ids if rare and i >= rare[0] and ids[0] == 1)


@dataclass
class Claims:
    """Combine every recorded vote for one final Collection."""

    sites: int
    totals: dict[str, int] = field(default_factory=dict)
    chosen: dict[tuple[str, Seq], int] = field(default_factory=dict)
    winners: dict[tuple[str, int], Result] = field(default_factory=dict)

    def add(
        self, scope: str, claim: str, prompt: Seq, widths: Seq, *, direct: int = 0
    ) -> None:
        """Enforce receiver eligibility and consistency of all raw tallies."""
        w, result = restore(claim, prompt)
        if direct:
            if w != (direct if direct in widths else 0):
                raise ValueError("Wrong opening width")
        elif self.chosen.setdefault((scope, widths), w) != w:
            raise ValueError("Inconsistent width")
        if result and self.winners.setdefault((scope, w), result) != result:
            raise ValueError("Inconsistent votes")

    def total(self, scope: str, value: str) -> None:
        """Keep the same number of returns on repeated alignments."""
        if self.totals.setdefault(scope, int(value)) != int(value):
            raise ValueError("Different original support")


def group(split: str) -> dict[Seq, Claims]:
    """Register both suffixes per opening without using the reference."""
    v = load(split)
    groups: dict[Seq, Claims] = {}
    with (OUTPUT / f"{split}.requests").open(encoding="ascii") as requests:
        for raw, d in zip(requests, records(OUTPUT / f"{split}.tsv"), strict=True):
            n = numbers(raw)
            _, q, length, c, w, mask = n[:6]
            p = n[6:]
            allowed = legal(v, p)
            if len(p) != q or sum(1 << i for i in allowed) != mask:
                raise ValueError("Wrong legal widths")
            g = groups.setdefault(p[-length:], Claims(int(d["sites"])))
            g.total("shared", d["disjoint"])
            g.total("shared_open", d["open"])
            g.add("literal", d["literal"], p, (1,), direct=1)
            for tag in ("", "_open"):
                possible = tuple(i for i in allowed if tag or i + length <= q)
                g.add("shared" + tag, d["shared" + tag], p, possible, direct=w)
                g.add("shared" + tag, d["own" + tag], p, possible)
                g.add("one" + tag, d["one" + tag], p, possible, direct=1)
            h = groups.setdefault(p[-c:], Claims(int(d["c_sites"])))
            h.total("shared", d["c_returns"])
            h.add("literal", d["c_literal"], p, (1,), direct=1)
            h.add("shared", d["c_shared"], p, allowed, direct=w)
    return groups


type Spots = dict[int, tuple[int, int]]


def mark(t: Index, hits: Sequence[int], n: int) -> dict[str, Spots]:
    """Read the first five and next ten positions to compare complete spans."""
    result: dict[str, Spots] = defaultdict(dict)
    text = t.text
    for p in hits:
        start = t.starts[t.row(p)]
        q = p - start + 1
        if text[start] not in text[p + 1 : p + 7]:
            continue
        a = tuple(text[start : start + min(5, q)])
        b = tuple(text[p + 1 : p + 11])
        if 0 in b:
            b = b[: b.index(0)]
        if not t.words[a[0]].isalpha():
            continue
        for w in range(1, len(a) + 1):
            if not t.words[a[w - 1]].isalpha() or not any(
                t.words[x].isalpha() and t.frequency(x) < 100000 for x in a[:w]
            ):
                continue
            h = next((j for j in range(6) if a[:w] == b[j : j + w]), None)
            if h is None:
                continue
            for tag in ("", "_open"):
                if not tag and n + w > q:
                    continue
                if w == 1:
                    result["one" + tag][p] = (h, 1)
                places = result["shared" + tag]
                if p not in places or places[p][0] >= h:
                    places[p] = (h, w)
    return result


def winner(t: Index, sites: Iterable[int], marks: Spots, take: int) -> Result | None:
    """Choose by frequency then first occurrence, preserving exact row End."""
    first: dict[Seq, int] = {}
    counts: Counter[Seq] = Counter()
    for p in sites:
        h, w = marks.get(p, (6, 0))
        span = tuple(t.text[p + 1 : p + 7 + w])
        if w:
            span = (span[:h] + tuple(range(-1, -take - 1, -1)) + span[h + w :])[:6]
        if 0 in span:
            span = span[: span.index(0) + 1]
        first.setdefault(span, p)
        counts[span] += 1
    if not counts:
        return None
    reply, votes = counts.most_common(1)[0]
    tied = sum(n == votes for n in counts.values()) > 1
    origin = first[reply]
    h, w = marks.get(origin, (6, 0))
    return Result(votes, tied, origin, w, h, reply)


def combine(a: Result | None, b: Result | None) -> Result | None:
    """Literal and marked proposals cannot tie on the same representation."""
    if not a:
        return b
    if not b:
        return a
    if a.votes == b.votes:
        return (a if a.position < b.position else b)._replace(tied=True)
    return a if a.votes > b.votes else b


def verify(t: Index, k: Seq, g: Claims) -> None:
    """Check support, width selection and every winning vote."""
    sites = origins(t, k)
    if len(sites) != g.sites:
        raise ValueError("Wrong witness count")
    marks = mark(t, sites, len(k))
    for group, total in g.totals.items():
        if total != len(marks[group]):
            raise ValueError("Wrong return count")
    for (scope, legal_widths), chosen in g.chosen.items():
        observed = Counter(w for _, w in marks[scope].values() if w in legal_widths)
        expected = (
            observed.most_common(1)[0][0] if observed else min(legal_widths, default=0)
        )
        if chosen != expected:
            raise ValueError("Wrong inferred recipient width")
    raw = winner(t, sites, {}, 0)
    limits: dict[str, Result | None] = {}
    for (scope, width), answer in g.winners.items():
        marked = marks[scope]
        if not marked:
            found = raw
        else:
            if scope not in limits:
                limits[scope] = winner(t, (p for p in sites if p not in marked), {}, 0)
            found = combine(limits[scope], winner(t, marked, marked, width))
        if found != answer:
            raise ValueError(f"Difference for {k} {scope} {width}, {found} vs {answer}")


def run(split: str) -> None:
    """Audit the complete suffix-only comparison."""
    checks = group(split)
    print(
        len(checks),
        "suffixes",
        sum(g.sites for g in checks.values()),
        "sites",
        flush=True,
    )
    t = Index(SOURCE / "index")
    for i, (k, g) in enumerate(checks.items(), 1):
        verify(t, k, g)
        if i % 25000 == 0:
            print(i, flush=True)
    print("All return proposals agree")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
