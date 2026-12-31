"""Replay every possible return, ignoring the writer's bound on literal votes."""

from __future__ import annotations

import argparse
from collections import Counter
from typing import TYPE_CHECKING, NamedTuple

from ai.training.completion.index import Index
from ai.training.recurrence.ledger import load, numbers, records
from ai.training.recurrence.suffix.audit import origins
from ai.training.recurrence.suffix.open.write import OUTPUT
from ai.training.recurrence.suffix.returns.audit import (
    legal,
    mark,
    restore,
    winner,
)
from ai.training.recurrence.suffix.write import INDEX, OUT

if TYPE_CHECKING:
    from collections.abc import Sequence

    from ai.training.recurrence.ledger import Seq
    from ai.training.recurrence.suffix.returns.audit import (
        Result,
        Spots,
    )


class Vote(NamedTuple):
    """A normalized marker continuation plus distinctness of supporting donors."""

    result: Result
    pages: bool
    forms: bool


def extract(raw: str, first: Seq, width: int) -> Vote | None:
    """Put the marker positions back before combining identical requests."""
    if raw == "-":
        return None
    data = numbers(raw)
    w, s = restore(" ".join(map(str, data[:6] + data[8:])), first)
    if not s or w != width or s.votes < 2 or s.offset == 6:
        raise ValueError("Invalid marker")
    return Vote(s, bool(data[6]), bool(data[7]))


class Answer(NamedTuple):
    """The chosen width and both interventions."""

    width: int
    single: Vote | None
    own: Vote | None


type Claims = dict[Seq, dict[Seq, Answer]]


def claims(split: str) -> tuple[dict[Seq, Seq], Claims]:
    """Reconstruct eligibility from the literal run, before testing any answer."""
    v = load(split)
    totals: dict[Seq, Seq] = {}
    chosen: Claims = {}
    votes = records(OUTPUT / f"{split}.tsv")
    prior = records(OUT / f"{split}.all.tsv")
    with (OUT / f"{split}.all.requests").open(encoding="ascii") as complete:
        for line, d in zip(complete, prior, strict=True):
            data = numbers(line)
            q = data[1]
            n = int(d["width"])
            if n == 0 or n >= q:
                continue
            first = data[2 : 2 + min(q - n, 5)]
            widths = legal(v, first)
            if not widths:
                continue
            a = next(votes)
            if data[:2] != (int(a["row"]), int(a["cut"])):
                raise ValueError("Missing or extra return request")
            k = data[-n:]
            sizes = (int(d["sites"]), int(a["returns"]), int(a["single"]))
            if totals.setdefault(k, sizes) != sizes:
                raise ValueError("Different eligibility in a repeated suffix")
            width = int(a["width"])
            if sizes[1] == 0:
                if width != widths[0] or a["one"] != "-" or a["own"] != "-":
                    raise ValueError("Accidental switch without returns")
                continue
            reply = Answer(
                width, extract(a["one"], first, 1), extract(a["own"], first, width)
            )
            if chosen.setdefault(k, {}).setdefault(widths, reply) != reply:
                raise ValueError("Different choice in a repeated suffix")
    if next(votes, None):
        raise ValueError("Excess requests")
    return totals, chosen


def unchanged(
    t: Index, sites: Sequence[int], marked: Spots, result: Result
) -> Result | None:
    """Find any literal competitor with more votes or an earlier tie."""
    counts: Counter[Seq] = Counter()
    first: dict[Seq, int] = {}
    tied = result.tied
    for p in sites:
        if p in marked:
            continue
        span = tuple(t.text[p + 1 : p + 7])
        if 0 in span:
            span = span[: span.index(0) + 1]
        first[span] = min(first.get(span, p), p)
        counts[span] += 1
        if counts[span] > result.votes:
            return None
        if counts[span] == result.votes:
            if first[span] < result.position:
                return None
            tied = True
    return result._replace(tied=tied)


def decide(t: Index, sites: Sequence[int], marked: Spots, w: int) -> Vote | None:
    """Select the marked continuation, then search for counterexamples."""
    if len(marked) < 2:
        return None
    lead = winner(t, marked, marked, w)
    if lead is None or lead.votes < 2:
        return None
    result = unchanged(t, sites, marked, lead)
    if not result:
        return None
    pages: set[int] = set()
    forms: set[Seq] = set()
    matches = 0
    for p, (h, u) in marked.items():
        if h != result.offset:
            continue
        donor = winner(t, [p], marked, w)
        if not donor or donor.phrase != result.phrase:
            continue
        r = t.row(p)
        pages.add(r)
        forms.add(tuple(t.text[t.starts[r] : t.starts[r] + u]))
        matches += 1
    if matches != result.votes:
        raise ValueError("Wrong support")
    return Vote(result, len(pages) > 1, len(forms) > 1)


def check(t: Index, k: Seq, counts: Seq, expected: dict[Seq, Answer]) -> None:
    """Independently rank widths and keep the earliest occurrence in a tie."""
    sites = origins(t, k)
    groups = mark(t, sites, len(k))
    shared = dict(sorted(groups["shared"].items()))
    one = dict(sorted(groups["one"].items()))
    if counts != (len(sites), len(shared), len(one)):
        raise ValueError("Wrong training counts")
    single = decide(t, sites, one, 1)
    cache: dict[int, Vote | None] = {}
    for widths, answer in expected.items():
        freq = Counter(w for _, w in shared.values() if w in widths)
        w = freq.most_common(1)[0][0] if freq else widths[0]
        if w not in cache:
            cache[w] = decide(t, sites, shared, w)
        replay = Answer(w, single if 1 in widths else None, cache[w])
        if answer != replay:
            raise ValueError(f"Different votes for {k} {widths}, {answer} vs {replay}")


def run(split: str) -> None:
    """Include all inactive opportunities as well as those that replace Whole."""
    totals, chosen = claims(split)
    print(len(totals), "suffixes", len(chosen), "with returns", flush=True)
    t = Index(INDEX)
    count = 0
    for j, (k, sizes) in enumerate(totals.items(), 1):
        check(t, k, sizes, chosen.get(k, {}))
        count += sizes[0]
        if j % 100000 == 0 or sizes[0] > 5000000:
            print(j, count, flush=True)
    print("Verified", count, "sites")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("split", choices=["dev", "test"])
    run(parser.parse_args().split)
